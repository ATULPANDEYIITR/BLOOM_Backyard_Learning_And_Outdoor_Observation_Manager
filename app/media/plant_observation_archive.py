"""plant_observation_archive module for BLOOM_Backyard_Learning_And_Outdoor_Observation_Manager.

Project purpose: Helps families and schools maintain small gardens, record plant growth, identify seasonal care needs and organise shared gardening activities.

This module is an extension point for the domain capability represented by
its filename. Keep business rules here and expose stable functions to the
service layer. Validate inputs at module boundaries.
"""
from __future__ import annotations

def validate_payload(payload: dict) -> dict:
    """Return a defensive copy of a non-empty mapping."""
    if not isinstance(payload, dict) or not payload:
        raise ValueError("payload must be a non-empty dictionary")
    return dict(payload)

def health_check() -> dict:
    """Return a minimal status response."""
    return {"module": "plant_observation_archive", "status": "ok"}
