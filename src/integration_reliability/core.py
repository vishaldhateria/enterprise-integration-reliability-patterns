from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class RetryClass(StrEnum):
    TRANSIENT = "transient"
    THROTTLED = "throttled"
    PERMANENT = "permanent"


@dataclass(frozen=True)
class CanonicalMessage:
    message_id: str
    message_type: str
    schema_version: str
    occurred_at: str
    payload: dict[str, Any]

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> CanonicalMessage:
        required = ("message_id", "message_type", "schema_version", "occurred_at", "payload")
        missing = [key for key in required if key not in value]
        if missing:
            raise ValueError(f"missing canonical fields: {', '.join(missing)}")
        payload = value["payload"]
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
        return cls(
            message_id=str(value["message_id"]),
            message_type=str(value["message_type"]),
            schema_version=str(value["schema_version"]),
            occurred_at=str(value["occurred_at"]),
            payload=payload,
        )


@dataclass(frozen=True)
class Outcome:
    message_id: str
    status: str
    reason: str = ""


@dataclass(frozen=True)
class BatchOutcome:
    succeeded: tuple[str, ...]
    failed: tuple[str, ...]


@dataclass(frozen=True)
class ReconciliationReport:
    missing: tuple[str, ...]
    unexpected: tuple[str, ...]


class ReliabilityEngine:
    def __init__(self, schemas: dict[str, set[str]]) -> None:
        self.schemas = {key: set(value) for key, value in schemas.items()}
        self._processed: set[str] = set()
        self._dead_letters: dict[str, CanonicalMessage] = {}

    def process(self, message: CanonicalMessage) -> Outcome:
        if message.message_id in self._processed:
            return Outcome(message.message_id, "duplicate", "idempotency key already committed")
        if message.schema_version not in self.schemas.get(message.message_type, set()):
            self._dead_letters[message.message_id] = message
            return Outcome(message.message_id, "dead_lettered", "unsupported schema version")
        self._processed.add(message.message_id)
        self._dead_letters.pop(message.message_id, None)
        return Outcome(message.message_id, "processed")

    def replay(self, message_id: str) -> Outcome:
        message = self._dead_letters.get(message_id)
        if message is None:
            return Outcome(message_id, "not_found", "dead letter does not exist")
        return self.process(message)

    @staticmethod
    def classify(status_code: int) -> RetryClass:
        if status_code == 429:
            return RetryClass.THROTTLED
        if status_code >= 500 or status_code in {408, 409, 425}:
            return RetryClass.TRANSIENT
        return RetryClass.PERMANENT

    def process_batch(self, messages: list[CanonicalMessage], fail_ids: set[str]) -> BatchOutcome:
        succeeded: list[str] = []
        failed: list[str] = []
        for message in messages:
            if message.message_id in fail_ids:
                failed.append(message.message_id)
                continue
            outcome = self.process(message)
            (succeeded if outcome.status in {"processed", "duplicate"} else failed).append(
                message.message_id
            )
        return BatchOutcome(tuple(succeeded), tuple(failed))

    def reconcile(self, expected_ids: set[str]) -> ReconciliationReport:
        return ReconciliationReport(
            tuple(sorted(expected_ids - self._processed)),
            tuple(sorted(self._processed - expected_ids)),
        )
