
"""Generate assessment evidence, audit trail, and integrity manifest."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from hitl_assessment.audit import AuditLogger
from hitl_assessment.evidence import EvidenceManager
from hitl_assessment.report import generate_assessment_report


ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    """Calculate the SHA-256 hash of a file."""
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def create_integrity_manifest(
    manifest_path: Path,
) -> dict:
    """Create a manifest for generated reports and evidence files."""

    directories = [
        ROOT / "evidence",
        ROOT / "reports",
    ]

    entries = []

    for directory in directories:
        if not directory.exists():
            continue

        for path in sorted(directory.rglob("*")):
            if not path.is_file():
                continue

            if path.resolve() == manifest_path.resolve():
                continue

            entries.append(
                {
                    "path": path.relative_to(ROOT).as_posix(),
                    "size_bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
            )

    manifest = {
        "manifest_version": "1.0",
        "algorithm": "SHA-256",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "file_count": len(entries),
        "files": entries,
    }

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate HITL assessment evidence and integrity records."
    )

    parser.add_argument(
        "--architecture",
        default="examples/support_agent_architecture.json",
    )

    parser.add_argument(
        "--rubric",
        default="rubric/hitl_readiness_v1.yaml",
    )

    parser.add_argument(
        "--output",
        default="reports",
    )

    args = parser.parse_args()

    print("=" * 65)
    print("HITL ASSESSMENT EVIDENCE GENERATION")
    print("=" * 65)

    # 1. Generate assessment report and evidence records.
    print("\n[1/5] Generating assessment report...")

    report = generate_assessment_report(
        architecture_path=str(ROOT / args.architecture),
        rubric_path=str(ROOT / args.rubric),
        output_directory=str(ROOT / args.output),
    )

    print("Assessment report generated.")
    print(f"Assessment ID: {report['assessment_id']}")
    print(f"Readiness: {report['readiness_status']}")

    # 2. Verify the evidence records created for this report.
    print("\n[2/5] Verifying assessment evidence...")

    evidence_manager = EvidenceManager(
        ROOT / "evidence" / "snapshots"
    )

    evidence_ids = (
        report["control_evidence"]
        + report["finding_evidence"]
        + [report["snapshot_evidence"]]
    )

    verified_count = 0

    for evidence_id in evidence_ids:
        if evidence_manager.verify(evidence_id):
            verified_count += 1

    print(f"Verified evidence records: {verified_count}/{len(evidence_ids)}")

    # 3. Append a privacy-checked audit event.
    print("\n[3/5] Recording assessment audit event...")

    audit_path = ROOT / "evidence" / "audit" / "assessment_audit.jsonl"
    audit_logger = AuditLogger(audit_path)

    audit_logger.append(
        "assessment_evidence_generated",
        {
            "assessment_id": report["assessment_id"],
            "architecture_id": report["architecture_id"],
            "readiness_status": report["readiness_status"],
            "score": report["score"],
            "controls_reviewed": report["total_controls"],
            "controls_passed": report["passed_controls"],
            "controls_failed": report["failed_controls"],
            "findings_count": report["total_findings"],
            "evidence_records_verified": verified_count,
        },
    )

    # 4. Verify the complete audit hash chain.
    print("\n[4/5] Verifying audit hash chain...")

    audit_valid = audit_logger.verify_integrity()

    if not audit_valid:
        raise RuntimeError("Audit integrity verification failed.")

    audit_event_count = len(audit_logger.read_events())

    print(f"Audit integrity: VALID")
    print(f"Audit events: {audit_event_count}")

    # 5. Save summary and create SHA-256 manifest.
    print("\n[5/5] Creating generation summary and integrity manifest...")

    reports_directory = ROOT / args.output
    reports_directory.mkdir(parents=True, exist_ok=True)

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assessment_id": report["assessment_id"],
        "architecture_id": report["architecture_id"],
        "score": report["score"],
        "readiness_status": report["readiness_status"],
        "controls_reviewed": report["total_controls"],
        "controls_passed": report["passed_controls"],
        "controls_failed": report["failed_controls"],
        "findings_count": report["total_findings"],
        "critical_blockers_count": len(report["critical_blockers"]),
        "evidence_records_created_for_assessment": len(evidence_ids),
        "evidence_records_verified": verified_count,
        "audit_integrity": "valid",
        "audit_events": audit_event_count,
    }

    summary_path = reports_directory / "evidence_generation_summary.json"

    summary_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    manifest_path = (
        ROOT / "evidence" / "security" / "integrity_manifest.json"
    )

    manifest = create_integrity_manifest(manifest_path)

    print(f"Manifest files: {manifest['file_count']}")

    # Verify every file listed in the newly generated manifest.
    print("\nVerifying SHA-256 manifest...")

    for entry in manifest["files"]:
        file_path = ROOT / entry["path"]

        if not file_path.is_file():
            raise RuntimeError(
                f"Manifest file is missing: {entry['path']}"
            )

        actual_hash = sha256_file(file_path)

        if actual_hash != entry["sha256"]:
            raise RuntimeError(
                f"SHA-256 mismatch: {entry['path']}"
            )

    print("Manifest integrity: VALID")

    print("\n" + "=" * 65)
    print("EVIDENCE GENERATION COMPLETED SUCCESSFULLY")
    print("=" * 65)
    print(f"Report:   {args.output}\\assessment_report.json")
    print("Summary:  reports\\evidence_generation_summary.json")
    print("Audit:    evidence\\audit\\assessment_audit.jsonl")
    print("Manifest: evidence\\security\\integrity_manifest.json")
    print(f"Verified evidence: {verified_count}")
    print(f"Manifest files: {manifest['file_count']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
