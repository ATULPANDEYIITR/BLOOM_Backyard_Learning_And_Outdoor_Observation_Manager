"""Observation-derived plant health and freshness insights.

The module reports recorded measurements only. It does not infer disease,
diagnose plants, or make species-specific horticultural recommendations.
"""
from __future__ import annotations

from datetime import date
from typing import Any

from .domain import DomainValidationError


def garden_observation_insights(
    service: Any,
    garden_id: str,
    *,
    as_of_date: date | None = None,
    stale_after_days: int = 14,
) -> dict[str, Any]:
    """Summarize observation freshness, health transitions and height changes."""
    if (
        isinstance(stale_after_days, bool)
        or not isinstance(stale_after_days, int)
        or not 1 <= stale_after_days <= 365
    ):
        raise DomainValidationError("stale_after_days must be an integer between 1 and 365")
    today = as_of_date or date.today()
    if not isinstance(today, date):
        raise DomainValidationError("as_of_date must be a date")

    garden = service.get_garden(garden_id)
    plants = service.list_plants(garden_id)
    observations = service.list_observations(garden_id)
    by_plant: dict[str, list[dict[str, Any]]] = {plant["id"]: [] for plant in plants}
    for observation in observations:
        by_plant.setdefault(observation["plant_id"], []).append(observation)

    reports: list[dict[str, Any]] = []
    for plant in plants:
        history = sorted(by_plant.get(plant["id"], []), key=lambda item: (item["observed_at"], item["id"]))
        latest = history[-1] if history else None
        previous = history[-2] if len(history) >= 2 else None
        days_since = None
        if latest is not None:
            days_since = (today - date.fromisoformat(latest["observed_at"][:10])).days

        measured_heights = [item for item in history if item["height_cm"] is not None]
        height_change = None
        if len(measured_heights) >= 2:
            height_change = round(
                float(measured_heights[-1]["height_cm"]) - float(measured_heights[-2]["height_cm"]),
                3,
            )

        latest_health = latest["health_status"] if latest else "unknown"
        previous_health = previous["health_status"] if previous else None
        health_changed = (
            previous_health is not None and latest_health != previous_health
        )
        reports.append({
            "plant_id": plant["id"],
            "plant_name": plant["name"],
            "observation_count": len(history),
            "latest_observed_at": latest["observed_at"] if latest else None,
            "days_since_observation": days_since,
            "observation_stale": latest is None or days_since > stale_after_days,
            "health_status": latest_health,
            "previous_health_status": previous_health,
            "health_changed": health_changed,
            "height_change_since_previous_measurement_cm": height_change,
            "height_declined": height_change is not None and height_change < 0,
            "health_attention": latest_health in {"fair", "poor"},
        })

    reports.sort(
        key=lambda item: (
            not item["health_attention"],
            not item["height_declined"],
            not item["observation_stale"],
            item["plant_name"].casefold(),
            item["plant_id"],
        )
    )
    return {
        "as_of_date": today.isoformat(),
        "stale_after_days": stale_after_days,
        "garden": garden,
        "plant_count": len(plants),
        "stale_plant_count": sum(item["observation_stale"] for item in reports),
        "health_attention_count": sum(item["health_attention"] for item in reports),
        "height_decline_count": sum(item["height_declined"] for item in reports),
        "health_transition_count": sum(item["health_changed"] for item in reports),
        "plants": reports,
    }
