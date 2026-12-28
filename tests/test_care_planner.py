from datetime import date
import pytest
from bloom_backyard_learning_and_outdoor_observation_manager import DomainValidationError, GardenService
from bloom_backyard_learning_and_outdoor_observation_manager.care_planner import plan_watering

def test_planner_creates_due_tasks_and_deduplicates():
    service = GardenService()
    garden = service.create_garden("Garden")
    service.add_plant(garden["id"], "Mint", planted_on="2026-01-01", watering_interval_days=3)
    service.add_plant(garden["id"], "Cactus", planted_on="2026-01-01")
    first = plan_watering(service, garden["id"], reference_date=date(2026, 1, 2), horizon_days=7)
    second = plan_watering(service, garden["id"], reference_date=date(2026, 1, 2), horizon_days=7)
    assert [task["due_date"] for task in first] == ["2026-01-04", "2026-01-07"]
    assert second == []
    assert len(service.list_care_tasks(garden["id"])) == 2

def test_planner_validates_horizon():
    service = GardenService()
    garden = service.create_garden("Garden")
    with pytest.raises(DomainValidationError):
        plan_watering(service, garden["id"], horizon_days=120)
