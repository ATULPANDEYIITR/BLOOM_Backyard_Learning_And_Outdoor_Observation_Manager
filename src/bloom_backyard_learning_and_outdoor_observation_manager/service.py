"""Backward-compatible generic record service."""
from copy import deepcopy
from threading import RLock
from collections.abc import Mapping
from typing import Any
from .models import ProjectRecord

class ProjectService:
    """Thread-safe in-memory generic service retained for API compatibility."""
    def __init__(self) -> None:
        self._records: dict[str, ProjectRecord] = {}
        self._lock = RLock()

    @staticmethod
    def _public(record: ProjectRecord) -> dict[str, Any]:
        return {**deepcopy(record.data), "id": record.id, "created_at": record.created_at}

    def create(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(payload, Mapping) or not payload:
            raise ValueError("payload must be a non-empty mapping")
        record = ProjectRecord(data=dict(payload))
        with self._lock:
            self._records[record.id] = record
        return self._public(record)

    def get(self, record_id: str) -> dict[str, Any]:
        with self._lock:
            record = self._records.get(record_id)
            if record is None:
                raise KeyError(f"Record not found: {record_id}")
            return self._public(record)

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            return [self._public(record) for record in self._records.values()]
