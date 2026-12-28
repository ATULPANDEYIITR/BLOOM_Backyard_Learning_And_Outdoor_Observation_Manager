"""Rule-based care scheduling without external weather or AI dependencies."""
from __future__ import annotations
from datetime import date, timedelta
from typing import Any
from .domain import DomainValidationError

def plan_watering(service: Any, garden_id: str, *, reference_date: date | None = None,
                  horizon_days: int = 7, actor: str = "care-planner") -> list[dict[str, Any]]:
    """Create missing watering tasks using the latest watering completion or planted_on date."""
    if isinstance(horizon_days, bool) or not isinstance(horizon_days, int) or not 1 <= horizon_days <= 90:
        raise DomainValidationError("horizon_days must be an integer between 1 and 90")
    start = reference_date or date.today()
    if not isinstance(start, date):
        raise DomainValidationError("reference_date must be a date")
    end = start + timedelta(days=horizon_days)
    plants = service.list_plants(garden_id)
    existing = service.list_care_tasks(garden_id)
    created: list[dict[str, Any]] = []
    for plant in plants:
        interval = plant["watering_interval_days"]
        if interval is None:
            continue
        tasks = [task for task in existing if task["plant_id"] == plant["id"] and task["category"] == "watering"]
        completed = [task for task in tasks if task["status"] == "completed" and task["completed_at"]]
        anchor = (date.fromisoformat(max(completed, key=lambda item: item["completed_at"])["completed_at"][:10])
                  if completed else date.fromisoformat(plant["planted_on"]))
        existing_dates = {task["due_date"] for task in tasks}
        due = anchor + timedelta(days=interval)
        while due <= end:
            due_text = due.isoformat()
            if due_text not in existing_dates:
                task = service.create_care_task(
                    garden_id, plant["id"], f"Water {plant['name']}", due_text,
                    category="watering", notes="Generated from the plant watering interval.", actor=actor,
                )
                created.append(task)
                existing_dates.add(due_text)
            due += timedelta(days=interval)
    return created
