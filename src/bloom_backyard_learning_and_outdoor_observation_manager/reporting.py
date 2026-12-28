"""Garden health summaries and interoperable CSV reports."""
from __future__ import annotations

import csv
from datetime import date, timedelta
from io import StringIO
from typing import Any

from .analytics import plant_growth_metrics
from .domain import DomainValidationError

HEALTH_STATES = ("excellent", "good", "fair", "poor", "unknown")


def garden_health_report(
    service: Any, garden_id: str, *, as_of_date: date | None = None, due_soon_days: int = 7
) -> dict[str, Any]:
    """Report each plant's latest condition and the garden's care backlog."""
    if isinstance(due_soon_days, bool) or not isinstance(due_soon_days, int) or not 0 <= due_soon_days <= 90:
        raise DomainValidationError("due_soon_days must be an integer between 0 and 90")
    today = as_of_date or date.today()
    if not isinstance(today, date):
        raise DomainValidationError("as_of_date must be a date")
    garden = service.get_garden(garden_id)
    plants = service.list_plants(garden_id)
    observations = service.list_observations(garden_id)
    tasks = service.list_care_tasks(garden_id)

    observations_by_plant: dict[str, list[dict[str, Any]]] = {plant["id"]: [] for plant in plants}
    for observation in observations:
        observations_by_plant.setdefault(observation["plant_id"], []).append(observation)

    health_counts = {state: 0 for state in HEALTH_STATES}
    plant_reports: list[dict[str, Any]] = []
    for plant in plants:
        history = observations_by_plant.get(plant["id"], [])
        latest = max(history, key=lambda item: item["observed_at"]) if history else None
        status = latest["health_status"] if latest else "unknown"
        health_counts[status] += 1
        days_since = None
        if latest:
            observed_date = date.fromisoformat(latest["observed_at"][:10])
            days_since = (today - observed_date).days
        plant_reports.append({
            "plant_id": plant["id"],
            "name": plant["name"],
            "latest_observed_at": latest["observed_at"] if latest else None,
            "days_since_observation": days_since,
            "latest_height_cm": latest["height_cm"] if latest else None,
            "latest_leaf_count": latest["leaf_count"] if latest else None,
            "health_status": status,
            "growth": plant_growth_metrics(history),
        })

    pending = [task for task in tasks if task["status"] == "pending"]
    overdue = [task for task in pending if date.fromisoformat(task["due_date"]) < today]
    due_soon_end = today + timedelta(days=due_soon_days)
    due_soon = [task for task in pending if today <= date.fromisoformat(task["due_date"]) <= due_soon_end]
    return {
        "as_of_date": today.isoformat(),
        "garden": garden,
        "plant_count": len(plants),
        "observation_count": len(observations),
        "health_counts": health_counts,
        "plants_without_observations": sum(item["latest_observed_at"] is None for item in plant_reports),
        "overdue_task_count": len(overdue),
        "due_soon_task_count": len(due_soon),
        "pending_task_count": len(pending),
        "plants": plant_reports,
        "overdue_tasks": overdue,
        "due_soon_tasks": due_soon,
    }


def export_observations_csv(service: Any, garden_id: str) -> str:
    """Export observation history with plant labels as RFC 4180-style CSV text."""
    plants = {plant["id"]: plant for plant in service.list_plants(garden_id)}
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("observed_at", "plant_id", "plant_name", "species", "height_cm", "leaf_count", "health_status", "notes"))
    for observation in service.list_observations(garden_id):
        plant = plants.get(observation["plant_id"], {})
        writer.writerow((
            observation["observed_at"], observation["plant_id"], plant.get("name", ""),
            plant.get("species", ""), observation["height_cm"], observation["leaf_count"],
            observation["health_status"], observation["notes"],
        ))
    return output.getvalue()


def export_care_tasks_csv(service: Any, garden_id: str) -> str:
    """Export scheduled and completed care tasks as CSV text."""
    plants = {plant["id"]: plant for plant in service.list_plants(garden_id)}
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("due_date", "plant_id", "plant_name", "title", "category", "status", "completed_at", "notes"))
    for task in service.list_care_tasks(garden_id):
        plant = plants.get(task["plant_id"], {})
        writer.writerow((
            task["due_date"], task["plant_id"], plant.get("name", ""), task["title"],
            task["category"], task["status"], task["completed_at"], task["notes"],
        ))
    return output.getvalue()
