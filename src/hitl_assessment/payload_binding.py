
"""Cryptographic binding between approval decisions and action payloads."""

import hashlib
import json
from typing import Any


class PayloadBindingError(Exception):
    """Raised when an approved payload does not match."""


def calculate_payload_hash(
    payload: dict[str, Any],
    payload_version: str,
) -> str:
    """Create a deterministic SHA-256 hash of payload and version."""

    if not payload_version.strip():
        raise PayloadBindingError("Payload version is required.")

    canonical_data = {
        "payload_version": payload_version,
        "payload": payload,
    }

    try:
        serialized = json.dumps(
            canonical_data,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise PayloadBindingError(
            f"Payload cannot be serialized safely: {exc}"
        ) from exc

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def verify_approved_payload(
    approved_hash: str,
    current_payload: dict[str, Any],
    current_version: str,
) -> bool:
    """Verify the current action matches the reviewed payload."""

    if not approved_hash or len(approved_hash) != 64:
        raise PayloadBindingError("Invalid approval payload hash.")

    current_hash = calculate_payload_hash(
        current_payload,
        current_version,
    )

    if current_hash != approved_hash:
        raise PayloadBindingError(
            "Action payload or version changed after approval."
        )

    return True
