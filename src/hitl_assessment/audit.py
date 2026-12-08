
"""Hash-chained audit trail with sensitive-data safeguards."""

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from uuid import uuid4


GENESIS_HASH = "GENESIS"

FORBIDDEN_KEY_PATTERN = re.compile(
    r"(^|_)(password|passwd|secret|token|api_key|"
    r"access_token|refresh_token|auth_token|"
    r"customer_id|email|phone|address)(_|$)",
    re.IGNORECASE,
)


class AuditError(Exception):
    """Raised when audit integrity or privacy validation fails."""


def validate_metadata(value, path="metadata"):
    """Reject sensitive metadata keys recursively."""

    if isinstance(value, dict):
        for key, item in value.items():
            if FORBIDDEN_KEY_PATTERN.search(str(key)):
                raise AuditError(
                    f"Sensitive metadata field rejected: {path}.{key}"
                )
            validate_metadata(item, f"{path}.{key}")

    elif isinstance(value, list):
        for index, item in enumerate(value):
            validate_metadata(item, f"{path}[{index}]")

    elif not isinstance(value, (str, int, float, bool, type(None))):
        raise AuditError(
            f"Unsupported metadata value at {path}."
        )


def calculate_event_hash(event):
    """Calculate SHA-256 over the canonical event representation."""

    content = {
        key: value
        for key, value in event.items()
        if key != "event_hash"
    }

    serialized = json.dumps(
        content,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


class AuditLogger:
    """Thread-safe JSONL audit logger."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()

    def append(self, event_type, metadata):
        validate_metadata(metadata)

        with self._lock:
            previous_hash = GENESIS_HASH

            if self.path.exists():
                existing = self.read_events()
                if existing:
                    previous_hash = existing[-1]["event_hash"]

            event = {
                "event_id": f"EVT-{uuid4().hex[:12].upper()}",
                "event_type": event_type,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "metadata": metadata,
                "previous_hash": previous_hash,
            }

            event["event_hash"] = calculate_event_hash(event)

            with self.path.open("a", encoding="utf-8") as file:
                file.write(
                    json.dumps(event, sort_keys=True) + "\n"
                )
                file.flush()

            return event

    def read_events(self):
        if not self.path.exists():
            return []

        events = []

        with self.path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                try:
                    event = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise AuditError(
                        f"Invalid audit JSON at line {line_number}."
                    ) from exc

                events.append(event)

        return events

    def verify_integrity(self):
        """Verify event hashes and the complete hash chain."""

        events = self.read_events()
        expected_previous = GENESIS_HASH

        for index, event in enumerate(events, start=1):
            if event.get("previous_hash") != expected_previous:
                raise AuditError(
                    f"Broken hash chain at event {index}."
                )

            expected_hash = calculate_event_hash(event)

            if event.get("event_hash") != expected_hash:
                raise AuditError(
                    f"Event hash mismatch at event {index}."
                )

            expected_previous = expected_hash

        return True
