
"""Evidence generation and integrity verification."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from hitl_assessment.audit import AuditError, validate_metadata


class EvidenceError(Exception):
    """Raised when evidence creation or verification fails."""


class EvidenceManager:
    """Save and verify structured assessment evidence."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def create(self, evidence_type, content):
        if not evidence_type.strip():
            raise EvidenceError("Evidence type is required.")

        if not isinstance(content, dict):
            raise EvidenceError("Evidence content must be a dictionary.")

        try:
            validate_metadata(content)
        except AuditError as exc:
            raise EvidenceError(
                f"Evidence privacy validation failed: {exc}"
            ) from exc

        try:
            serialized = json.dumps(
                content,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            )
        except (TypeError, ValueError) as exc:
            raise EvidenceError(
                f"Evidence cannot be serialized: {exc}"
            ) from exc

        evidence_id = f"EVID-{uuid4().hex[:12].upper()}"
        content_hash = hashlib.sha256(
            serialized.encode("utf-8")
        ).hexdigest()

        record = {
            "evidence_id": evidence_id,
            "evidence_type": evidence_type,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "content": content,
            "sha256": content_hash,
        }

        destination = self.directory / f"{evidence_id}.json"

        try:
            destination.write_text(
                json.dumps(record, indent=2, sort_keys=True),
                encoding="utf-8",
            )
        except OSError as exc:
            raise EvidenceError(
                f"Unable to write evidence: {exc}"
            ) from exc

        return record

    def verify(self, evidence_id):
        if not evidence_id.startswith("EVID-"):
            raise EvidenceError("Invalid evidence identifier.")

        path = self.directory / f"{evidence_id}.json"

        if not path.is_file():
            raise EvidenceError("Evidence record not found.")

        try:
            record = json.loads(path.read_text(encoding="utf-8"))
            serialized = json.dumps(
                record["content"],
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            )
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
            raise EvidenceError(
                f"Evidence record is invalid: {exc}"
            ) from exc

        expected_hash = hashlib.sha256(
            serialized.encode("utf-8")
        ).hexdigest()

        if record.get("sha256") != expected_hash:
            raise EvidenceError("Evidence integrity verification failed.")

        return True
