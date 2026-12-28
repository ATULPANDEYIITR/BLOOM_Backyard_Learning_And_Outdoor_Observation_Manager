"""Versioned JSON export helpers for garden records."""
from __future__ import annotations
import json
from typing import Any

EXPORT_SCHEMA_VERSION = 1

def garden_export_dict(service: Any, garden_id: str) -> dict[str, Any]:
    """Return a stable, versioned snapshot suitable for backup or transfer."""
    return {"schema_version": EXPORT_SCHEMA_VERSION, "garden": service.get_garden(garden_id),
            "plants": service.list_plants(garden_id), "observations": service.list_observations(garden_id),
            "care_tasks": service.list_care_tasks(garden_id)}

def export_garden_json(service: Any, garden_id: str) -> str:
    """Serialize a garden snapshot as deterministic, human-readable JSON."""
    return json.dumps(garden_export_dict(service, garden_id), indent=2, sort_keys=True)
