"""Deterministic growth and garden outcome calculations."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Iterable

def plant_growth_metrics(observations: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Calculate growth from the earliest and latest dated height measurements."""
    values = [item for item in observations if item.get("height_cm") is not None]
    values.sort(key=lambda item: item["observed_at"])
    if not values:
        return {"measurement_count": 0, "first_height_cm": None, "latest_height_cm": None,
                "growth_cm": None, "growth_rate_cm_per_day": None, "latest_observed_at": None}
    first, latest = values[0], values[-1]
    first_at = datetime.fromisoformat(first["observed_at"].replace("Z", "+00:00"))
    latest_at = datetime.fromisoformat(latest["observed_at"].replace("Z", "+00:00"))
    elapsed_days = (latest_at - first_at).total_seconds() / 86400
    growth = round(float(latest["height_cm"]) - float(first["height_cm"]), 3)
    rate = round(growth / elapsed_days, 4) if elapsed_days > 0 else None
    return {"measurement_count": len(values), "first_height_cm": float(first["height_cm"]),
            "latest_height_cm": float(latest["height_cm"]), "growth_cm": growth,
            "growth_rate_cm_per_day": rate, "latest_observed_at": latest["observed_at"]}

def garden_summary(service: Any, garden_id: str) -> dict[str, Any]:
    """Build counts and per-plant growth metrics through the service boundary."""
    garden = service.get_garden(garden_id)
    plants = service.list_plants(garden_id)
    tasks = service.list_care_tasks(garden_id)
    observations = service.list_observations(garden_id)
    by_plant = {plant["id"]: [] for plant in plants}
    for observation in observations:
        by_plant.setdefault(observation["plant_id"], []).append(observation)
    reports = [{"plant_id": plant["id"], "name": plant["name"],
                "growth": plant_growth_metrics(by_plant.get(plant["id"], []))}
               for plant in plants]
    return {"garden": garden, "plant_count": len(plants), "observation_count": len(observations),
            "care_task_count": len(tasks),
            "pending_task_count": sum(task["status"] == "pending" for task in tasks),
            "completed_task_count": sum(task["status"] == "completed" for task in tasks),
            "plants": reports}
