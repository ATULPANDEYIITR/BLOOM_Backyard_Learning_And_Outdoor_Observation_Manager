"""Application workflows for gardens, plants, observations and care tasks."""
from __future__ import annotations
from dataclasses import asdict, replace
from typing import Any
from ..domain import AuditEvent, CareTask, DomainValidationError, EntityNotFoundError, Garden, Observation, Plant, utc_now
from ..repository import GardenRepository, InMemoryGardenRepository

class GardenService:
    """Coordinate domain rules and repository operations for garden workflows."""
    def __init__(self, repository: GardenRepository | None = None) -> None:
        self.repository: GardenRepository = repository or InMemoryGardenRepository()

    @staticmethod
    def _public(item: Any) -> dict[str, Any]:
        return asdict(item)

    def _audit(self, action: str, resource_type: str, resource_id: str, actor: str,
               metadata: dict[str, Any] | None = None) -> None:
        self.repository.append_audit_event(AuditEvent(
            action=action, resource_type=resource_type, resource_id=resource_id,
            actor=actor, metadata=metadata or {},
        ))

    def _garden(self, garden_id: str) -> Garden:
        garden = self.repository.get_garden(garden_id)
        if garden is None:
            raise EntityNotFoundError(f"Garden not found: {garden_id}")
        return garden

    def _plant(self, plant_id: str) -> Plant:
        plant = self.repository.get_plant(plant_id)
        if plant is None:
            raise EntityNotFoundError(f"Plant not found: {plant_id}")
        return plant

    def create_garden(self, name: str, location: str = "", notes: str = "", actor: str = "system") -> dict[str, Any]:
        garden = Garden(name=name, location=location, notes=notes)
        self.repository.save_garden(garden)
        self._audit("garden.created", "garden", garden.id, actor)
        return self._public(garden)

    def get_garden(self, garden_id: str) -> dict[str, Any]:
        return self._public(self._garden(garden_id))

    def list_gardens(self, include_archived: bool = False) -> list[dict[str, Any]]:
        return [self._public(item) for item in self.repository.list_gardens()
                if include_archived or item.status == "active"]

    def archive_garden(self, garden_id: str, actor: str = "system") -> dict[str, Any]:
        garden = self._garden(garden_id)
        if garden.status == "archived":
            return self._public(garden)
        archived = replace(garden, status="archived", updated_at=utc_now())
        self.repository.save_garden(archived)
        self._audit("garden.archived", "garden", garden.id, actor)
        return self._public(archived)

    def add_plant(self, garden_id: str, name: str, species: str = "", planted_on: str | None = None,
                  watering_interval_days: int | None = None, notes: str = "", actor: str = "system") -> dict[str, Any]:
        garden = self._garden(garden_id)
        if garden.status != "active":
            raise DomainValidationError("cannot add plants to an archived garden")
        values: dict[str, Any] = {"garden_id": garden_id, "name": name, "species": species,
                                  "watering_interval_days": watering_interval_days, "notes": notes}
        if planted_on is not None:
            values["planted_on"] = planted_on
        plant = Plant(**values)
        self.repository.save_plant(plant)
        self._audit("plant.created", "plant", plant.id, actor, {"garden_id": garden_id})
        return self._public(plant)

    def get_plant(self, plant_id: str) -> dict[str, Any]:
        return self._public(self._plant(plant_id))

    def list_plants(self, garden_id: str) -> list[dict[str, Any]]:
        self._garden(garden_id)
        return [self._public(item) for item in self.repository.list_plants(garden_id)]

    def record_observation(self, garden_id: str, plant_id: str, *, observed_at: str | None = None,
                           height_cm: float | None = None, leaf_count: int | None = None,
                           health_status: str = "unknown", notes: str = "", actor: str = "system") -> dict[str, Any]:
        garden = self._garden(garden_id)
        plant = self._plant(plant_id)
        if plant.garden_id != garden_id:
            raise DomainValidationError("plant does not belong to the specified garden")
        if garden.status != "active":
            raise DomainValidationError("cannot record observations in an archived garden")
        values: dict[str, Any] = {"garden_id": garden_id, "plant_id": plant_id,
                                  "height_cm": height_cm, "leaf_count": leaf_count,
                                  "health_status": health_status, "notes": notes}
        if observed_at is not None:
            values["observed_at"] = observed_at
        observation = Observation(**values)
        if height_cm is None and leaf_count is None and health_status == "unknown" and not observation.notes:
            raise DomainValidationError("an observation must contain at least one measurement or note")
        self.repository.save_observation(observation)
        self._audit("observation.recorded", "observation", observation.id, actor,
                    {"garden_id": garden_id, "plant_id": plant_id})
        return self._public(observation)

    def list_observations(self, garden_id: str, plant_id: str | None = None) -> list[dict[str, Any]]:
        self._garden(garden_id)
        if plant_id is not None and self._plant(plant_id).garden_id != garden_id:
            raise DomainValidationError("plant does not belong to the specified garden")
        items = self.repository.list_observations(garden_id, plant_id)
        items.sort(key=lambda item: item.observed_at)
        return [self._public(item) for item in items]

    def create_care_task(self, garden_id: str, plant_id: str, title: str, due_date: str,
                         category: str = "other", notes: str = "", actor: str = "system") -> dict[str, Any]:
        garden = self._garden(garden_id)
        plant = self._plant(plant_id)
        if plant.garden_id != garden_id:
            raise DomainValidationError("plant does not belong to the specified garden")
        if garden.status != "active":
            raise DomainValidationError("cannot schedule care tasks in an archived garden")
        task = CareTask(garden_id=garden_id, plant_id=plant_id, title=title,
                        due_date=due_date, category=category, notes=notes)
        self.repository.save_task(task)
        self._audit("care_task.created", "care_task", task.id, actor,
                    {"garden_id": garden_id, "plant_id": plant_id})
        return self._public(task)

    def list_care_tasks(self, garden_id: str, plant_id: str | None = None) -> list[dict[str, Any]]:
        self._garden(garden_id)
        if plant_id is not None and self._plant(plant_id).garden_id != garden_id:
            raise DomainValidationError("plant does not belong to the specified garden")
        items = self.repository.list_tasks(garden_id, plant_id)
        items.sort(key=lambda item: (item.due_date, item.created_at))
        return [self._public(item) for item in items]

    def complete_care_task(self, task_id: str, actor: str = "system") -> dict[str, Any]:
        task = self.repository.get_task(task_id)
        if task is None:
            raise EntityNotFoundError(f"Care task not found: {task_id}")
        if task.status != "pending":
            raise DomainValidationError("only pending care tasks can be completed")
        completed = replace(task, status="completed", completed_at=utc_now())
        self.repository.save_task(completed)
        self._audit("care_task.completed", "care_task", task.id, actor)
        return self._public(completed)

    def skip_care_task(self, task_id: str, actor: str = "system") -> dict[str, Any]:
        task = self.repository.get_task(task_id)
        if task is None:
            raise EntityNotFoundError(f"Care task not found: {task_id}")
        if task.status != "pending":
            raise DomainValidationError("only pending care tasks can be skipped")
        skipped = replace(task, status="skipped")
        self.repository.save_task(skipped)
        self._audit("care_task.skipped", "care_task", task.id, actor)
        return self._public(skipped)

    def list_audit_events(self, resource_id: str | None = None) -> list[dict[str, Any]]:
        return [self._public(item) for item in self.repository.list_audit_events(resource_id)]
