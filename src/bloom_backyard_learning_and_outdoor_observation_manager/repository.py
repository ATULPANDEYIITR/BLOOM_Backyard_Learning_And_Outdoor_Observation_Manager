"""Repository contracts and a thread-safe in-memory implementation."""
from __future__ import annotations
from copy import deepcopy
from threading import RLock
from typing import Protocol
from .domain import AuditEvent, CareTask, Garden, Observation, Plant

class GardenRepository(Protocol):
    def save_garden(self, item: Garden) -> None: ...
    def get_garden(self, item_id: str) -> Garden | None: ...
    def list_gardens(self) -> list[Garden]: ...
    def save_plant(self, item: Plant) -> None: ...
    def get_plant(self, item_id: str) -> Plant | None: ...
    def list_plants(self, garden_id: str) -> list[Plant]: ...
    def save_observation(self, item: Observation) -> None: ...
    def list_observations(self, garden_id: str, plant_id: str | None = None) -> list[Observation]: ...
    def save_task(self, item: CareTask) -> None: ...
    def get_task(self, item_id: str) -> CareTask | None: ...
    def list_tasks(self, garden_id: str, plant_id: str | None = None) -> list[CareTask]: ...
    def append_audit_event(self, item: AuditEvent) -> None: ...
    def list_audit_events(self, resource_id: str | None = None) -> list[AuditEvent]: ...

class InMemoryGardenRepository:
    """Thread-safe repository returning defensive copies of records."""
    def __init__(self) -> None:
        self._gardens: dict[str, Garden] = {}
        self._plants: dict[str, Plant] = {}
        self._observations: dict[str, Observation] = {}
        self._tasks: dict[str, CareTask] = {}
        self._events: list[AuditEvent] = []
        self._lock = RLock()

    def save_garden(self, item: Garden) -> None:
        with self._lock:
            self._gardens[item.id] = deepcopy(item)

    def get_garden(self, item_id: str) -> Garden | None:
        with self._lock:
            item = self._gardens.get(item_id)
            return deepcopy(item) if item is not None else None

    def list_gardens(self) -> list[Garden]:
        with self._lock:
            return deepcopy(list(self._gardens.values()))

    def save_plant(self, item: Plant) -> None:
        with self._lock:
            self._plants[item.id] = deepcopy(item)

    def get_plant(self, item_id: str) -> Plant | None:
        with self._lock:
            item = self._plants.get(item_id)
            return deepcopy(item) if item is not None else None

    def list_plants(self, garden_id: str) -> list[Plant]:
        with self._lock:
            return deepcopy([item for item in self._plants.values() if item.garden_id == garden_id])

    def save_observation(self, item: Observation) -> None:
        with self._lock:
            self._observations[item.id] = deepcopy(item)

    def list_observations(self, garden_id: str, plant_id: str | None = None) -> list[Observation]:
        with self._lock:
            values = [item for item in self._observations.values() if item.garden_id == garden_id]
            if plant_id is not None:
                values = [item for item in values if item.plant_id == plant_id]
            return deepcopy(values)

    def save_task(self, item: CareTask) -> None:
        with self._lock:
            self._tasks[item.id] = deepcopy(item)

    def get_task(self, item_id: str) -> CareTask | None:
        with self._lock:
            item = self._tasks.get(item_id)
            return deepcopy(item) if item is not None else None

    def list_tasks(self, garden_id: str, plant_id: str | None = None) -> list[CareTask]:
        with self._lock:
            values = [item for item in self._tasks.values() if item.garden_id == garden_id]
            if plant_id is not None:
                values = [item for item in values if item.plant_id == plant_id]
            return deepcopy(values)

    def append_audit_event(self, item: AuditEvent) -> None:
        with self._lock:
            self._events.append(deepcopy(item))

    def list_audit_events(self, resource_id: str | None = None) -> list[AuditEvent]:
        with self._lock:
            values = self._events
            if resource_id is not None:
                values = [event for event in values if event.resource_id == resource_id]
            return deepcopy(values)
