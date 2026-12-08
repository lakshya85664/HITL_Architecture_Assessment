
import hashlib
import json
from pathlib import Path

from scripts import generate_evidence


def test_sha256_file_returns_correct_hash(tmp_path):
    """The helper should return the standard SHA-256 hash."""

    test_file = tmp_path / "sample.txt"
    test_file.write_text("HITL evidence integrity test", encoding="utf-8")

    expected_hash = hashlib.sha256(
        b"HITL evidence integrity test"
    ).hexdigest()

    actual_hash = generate_evidence.sha256_file(test_file)

    assert actual_hash == expected_hash


def test_sha256_file_handles_binary_content(tmp_path):
    """The helper should correctly hash binary files."""

    test_file = tmp_path / "sample.bin"
    content = bytes([0, 1, 2, 127, 128, 255])
    test_file.write_bytes(content)

    expected_hash = hashlib.sha256(content).hexdigest()

    assert generate_evidence.sha256_file(test_file) == expected_hash


def test_manifest_contains_evidence_and_report_files(tmp_path, monkeypatch):
    """The manifest should include files under evidence and reports."""

    project_root = tmp_path

    evidence_dir = project_root / "evidence" / "tests"
    reports_dir = project_root / "reports"

    evidence_dir.mkdir(parents=True)
    reports_dir.mkdir(parents=True)

    evidence_file = evidence_dir / "sample_evidence.json"
    report_file = reports_dir / "sample_report.json"

    evidence_file.write_text(
        json.dumps({"status": "verified"}),
        encoding="utf-8",
    )
    report_file.write_text(
        json.dumps({"score": 85}),
        encoding="utf-8",
    )

    monkeypatch.setattr(generate_evidence, "ROOT", project_root)

    manifest_path = (
        project_root
        / "evidence"
        / "security"
        / "integrity_manifest.json"
    )

    manifest = generate_evidence.create_integrity_manifest(
        manifest_path
    )

    listed_paths = {
        entry["path"] for entry in manifest["files"]
    }

    assert "evidence/tests/sample_evidence.json" in listed_paths
    assert "reports/sample_report.json" in listed_paths
    assert manifest["file_count"] == 2
    assert manifest["algorithm"] == "SHA-256"


def test_manifest_records_correct_file_sizes_and_hashes(
    tmp_path,
    monkeypatch,
):
    """Each manifest entry should contain the correct size and hash."""

    project_root = tmp_path

    evidence_dir = project_root / "evidence" / "tests"
    evidence_dir.mkdir(parents=True)

    content = b"verified assessment evidence"
    evidence_file = evidence_dir / "record.bin"
    evidence_file.write_bytes(content)

    monkeypatch.setattr(generate_evidence, "ROOT", project_root)

    manifest_path = (
        project_root
        / "evidence"
        / "security"
        / "integrity_manifest.json"
    )

    manifest = generate_evidence.create_integrity_manifest(
        manifest_path
    )

    entry = next(
        item
        for item in manifest["files"]
        if item["path"] == "evidence/tests/record.bin"
    )

    assert entry["size_bytes"] == len(content)
    assert entry["sha256"] == hashlib.sha256(content).hexdigest()


def test_manifest_does_not_include_itself(tmp_path, monkeypatch):
    """A manifest must not contain its own hash entry."""

    project_root = tmp_path

    evidence_dir = project_root / "evidence" / "tests"
    evidence_dir.mkdir(parents=True)

    (evidence_dir / "sample.json").write_text(
        '{"valid": true}',
        encoding="utf-8",
    )

    monkeypatch.setattr(generate_evidence, "ROOT", project_root)

    manifest_path = (
        project_root
        / "evidence"
        / "security"
        / "integrity_manifest.json"
    )

    manifest = generate_evidence.create_integrity_manifest(
        manifest_path
    )

    listed_paths = [
        entry["path"] for entry in manifest["files"]
    ]

    assert (
        "evidence/security/integrity_manifest.json"
        not in listed_paths
    )


def test_manifest_is_saved_as_valid_json(tmp_path, monkeypatch):
    """The generated manifest should be readable JSON."""

    project_root = tmp_path

    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True)

    (reports_dir / "report.json").write_text(
        '{"readiness": "not_ready"}',
        encoding="utf-8",
    )

    monkeypatch.setattr(generate_evidence, "ROOT", project_root)

    manifest_path = (
        project_root
        / "evidence"
        / "security"
        / "integrity_manifest.json"
    )

    manifest = generate_evidence.create_integrity_manifest(
        manifest_path
    )

    saved_manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    assert saved_manifest == manifest
    assert saved_manifest["manifest_version"] == "1.0"
    assert saved_manifest["algorithm"] == "SHA-256"
