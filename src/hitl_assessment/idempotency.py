
"""Idempotent execution registry for simulated external actions."""

from dataclasses import dataclass, field
from enum import Enum
from threading import RLock


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    PARTIAL = "partial"
    FAILED = "failed"


class IdempotencyError(Exception):
    """Raised when an idempotency conflict occurs."""


@dataclass
class ExecutionRecord:
    idempotency_key: str
    payload_hash: str
    status: ExecutionStatus = ExecutionStatus.PENDING
    result: str | None = None


@dataclass
class IdempotencyRegistry:
    """Thread-safe in-memory idempotency registry."""

    _records: dict[str, ExecutionRecord] = field(default_factory=dict)
    _lock: RLock = field(default_factory=RLock)

    def begin(
        self,
        idempotency_key: str,
        payload_hash: str,
    ) -> ExecutionRecord:
        if not idempotency_key.strip():
            raise IdempotencyError("Idempotency key is required.")

        if not payload_hash.strip():
            raise IdempotencyError("Payload hash is required.")

        with self._lock:
            existing = self._records.get(idempotency_key)

            if existing is not None:
                if existing.payload_hash != payload_hash:
                    raise IdempotencyError(
                        "Idempotency key reused with a different payload."
                    )

                if existing.status != ExecutionStatus.FAILED:
                    raise IdempotencyError(
                        "Duplicate or replayed execution rejected."
                    )

                existing.status = ExecutionStatus.PENDING
                existing.result = None
                return existing

            record = ExecutionRecord(
                idempotency_key=idempotency_key,
                payload_hash=payload_hash,
            )

            self._records[idempotency_key] = record
            return record

    def complete(
        self,
        idempotency_key: str,
        result: str,
        status: ExecutionStatus = ExecutionStatus.COMPLETED,
    ) -> ExecutionRecord:
        if status not in {
            ExecutionStatus.COMPLETED,
            ExecutionStatus.PARTIAL,
            ExecutionStatus.FAILED,
        }:
            raise IdempotencyError("Invalid terminal execution status.")

        with self._lock:
            record = self._records.get(idempotency_key)

            if record is None:
                raise IdempotencyError("Execution record not found.")

            if record.status != ExecutionStatus.PENDING:
                raise IdempotencyError(
                    "Execution is not in a pending state."
                )

            record.status = status
            record.result = result
            return record
