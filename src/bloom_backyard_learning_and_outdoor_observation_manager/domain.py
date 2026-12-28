"""Validated domain entities and shared validation helpers for BLOOM."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from math import isfinite
from typing import Any
from uuid import uuid4

class DomainValidationError(ValueError):
    """Raised when a domain value violates a business constraint."""

class EntityNotFoundError(LookupError):
    """Raised when a requested garden resource does not exist."""

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def _text(value: Any, field_name: str, *, required: bool = True, maximum: int = 500) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str):
        raise DomainValidationError(f"{field_name} must be text")
    normalized = value.strip()
    if required and not normalized:
        raise DomainValidationError(f"{field_name} is required")
    if len(normalized) > maximum:
        raise DomainValidationError(f"{field_name} must be at most {maximum} characters")
    return normalized

def _iso_datetime(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DomainValidationError(f"{field_name} must be an ISO-8601 datetime")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DomainValidationError(f"{field_name} must be an ISO-8601 datetime") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise DomainValidationError(f"{field_name} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat()

def _iso_date(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DomainValidationError(f"{field_name} must be an ISO-8601 date")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise DomainValidationError(f"{field_name} must be an ISO-8601 date") from exc

def _non_negative_number(value: Any, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainValidationError(f"{field_name} must be a number")
    number = float(value)
    if not isfinite(number) or number < 0:
        raise DomainValidationError(f"{field_name} must be a finite non-negative number")
    return number

@dataclass(frozen=True, slots=True)
class Garden:
    """A managed garden belonging to a household, class or learning group."""
    name: str
    location: str = ""
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid4()))
    status: str = "active"
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", _text(self.name, "name", maximum=120))
        object.__setattr__(self, "location", _text(self.location, "location", required=False, maximum=160))
        object.__setattr__(self, "notes", _text(self.notes, "notes", required=False, maximum=2000))
        object.__setattr__(self, "id", _text(self.id, "id", maximum=80))
        if not isinstance(self.status, str) or self.status not in {"active", "archived"}:
            raise DomainValidationError("status must be 'active' or 'archived'")
        object.__setattr__(self, "created_at", _iso_datetime(self.created_at, "created_at"))
        object.__setattr__(self, "updated_at", _iso_datetime(self.updated_at, "updated_at"))

@dataclass(frozen=True, slots=True)
class Plant:
    """A plant tracked within a garden."""
    garden_id: str
    name: str
    species: str = ""
    planted_on: str = field(default_factory=lambda: date.today().isoformat())
    watering_interval_days: int | None = None
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        object.__setattr__(self, "garden_id", _text(self.garden_id, "garden_id", maximum=80))
        object.__setattr__(self, "name", _text(self.name, "name", maximum=120))
        object.__setattr__(self, "species", _text(self.species, "species", required=False, maximum=120))
        object.__setattr__(self, "planted_on", _iso_date(self.planted_on, "planted_on"))
        object.__setattr__(self, "notes", _text(self.notes, "notes", required=False, maximum=2000))
        object.__setattr__(self, "id", _text(self.id, "id", maximum=80))
        if self.watering_interval_days is not None:
            if isinstance(self.watering_interval_days, bool) or not isinstance(self.watering_interval_days, int):
                raise DomainValidationError("watering_interval_days must be an integer")
            if not 1 <= self.watering_interval_days <= 365:
                raise DomainValidationError("watering_interval_days must be between 1 and 365")
        object.__setattr__(self, "created_at", _iso_datetime(self.created_at, "created_at"))

@dataclass(frozen=True, slots=True)
class Observation:
    """A dated measurement or qualitative observation about a plant."""
    garden_id: str
    plant_id: str
    observed_at: str = field(default_factory=utc_now)
    height_cm: float | None = None
    leaf_count: int | None = None
    health_status: str = "unknown"
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        object.__setattr__(self, "garden_id", _text(self.garden_id, "garden_id", maximum=80))
        object.__setattr__(self, "plant_id", _text(self.plant_id, "plant_id", maximum=80))
        object.__setattr__(self, "observed_at", _iso_datetime(self.observed_at, "observed_at"))
        if self.height_cm is not None:
            object.__setattr__(self, "height_cm", _non_negative_number(self.height_cm, "height_cm"))
        if self.leaf_count is not None:
            if isinstance(self.leaf_count, bool) or not isinstance(self.leaf_count, int) or self.leaf_count < 0:
                raise DomainValidationError("leaf_count must be a non-negative integer")
        if not isinstance(self.health_status, str) or self.health_status not in {"excellent", "good", "fair", "poor", "unknown"}:
            raise DomainValidationError("health_status must be excellent, good, fair, poor or unknown")
        object.__setattr__(self, "notes", _text(self.notes, "notes", required=False, maximum=2000))
        object.__setattr__(self, "id", _text(self.id, "id", maximum=80))
        object.__setattr__(self, "created_at", _iso_datetime(self.created_at, "created_at"))

@dataclass(frozen=True, slots=True)
class CareTask:
    """A scheduled care activity for one plant."""
    garden_id: str
    plant_id: str
    title: str
    due_date: str
    category: str = "other"
    status: str = "pending"
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=utc_now)
    completed_at: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "garden_id", _text(self.garden_id, "garden_id", maximum=80))
        object.__setattr__(self, "plant_id", _text(self.plant_id, "plant_id", maximum=80))
        object.__setattr__(self, "title", _text(self.title, "title", maximum=160))
        object.__setattr__(self, "due_date", _iso_date(self.due_date, "due_date"))
        if not isinstance(self.category, str) or self.category not in {"watering", "fertilizing", "pruning", "harvesting", "other"}:
            raise DomainValidationError("invalid care task category")
        if not isinstance(self.status, str) or self.status not in {"pending", "completed", "skipped"}:
            raise DomainValidationError("status must be pending, completed or skipped")
        object.__setattr__(self, "notes", _text(self.notes, "notes", required=False, maximum=2000))
        object.__setattr__(self, "id", _text(self.id, "id", maximum=80))
        object.__setattr__(self, "created_at", _iso_datetime(self.created_at, "created_at"))
        if self.completed_at is not None:
            object.__setattr__(self, "completed_at", _iso_datetime(self.completed_at, "completed_at"))
        if self.status == "completed" and self.completed_at is None:
            raise DomainValidationError("completed tasks require completed_at")

@dataclass(frozen=True, slots=True)
class AuditEvent:
    """Append-only record of a domain mutation."""
    action: str
    resource_type: str
    resource_id: str
    actor: str = "system"
    metadata: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        object.__setattr__(self, "action", _text(self.action, "action", maximum=80))
        object.__setattr__(self, "resource_type", _text(self.resource_type, "resource_type", maximum=80))
        object.__setattr__(self, "resource_id", _text(self.resource_id, "resource_id", maximum=80))
        object.__setattr__(self, "actor", _text(self.actor, "actor", maximum=80))
        object.__setattr__(self, "id", _text(self.id, "id", maximum=80))
        object.__setattr__(self, "occurred_at", _iso_datetime(self.occurred_at, "occurred_at"))
        if not isinstance(self.metadata, dict):
            raise DomainValidationError("metadata must be a dictionary")
        object.__setattr__(self, "metadata", dict(self.metadata))
