import pytest
from bloom_backyard_learning_and_outdoor_observation_manager import DomainValidationError, EntityNotFoundError, GardenService, InMemoryGardenRepository

def setup_service():
    return GardenService(InMemoryGardenRepository())

def test_garden_plant_and_observation_lifecycle():
    service = setup_service()
    garden = service.create_garden("School courtyard", "North block", actor="teacher-1")
    plant = service.add_plant(garden["id"], "Sunflower", species="Helianthus", planted_on="2026-01-01")
    observation = service.record_observation(
        garden["id"], plant["id"], observed_at="2026-01-03T09:00:00+05:30",
        height_cm=12.5, leaf_count=4, health_status="good", actor="teacher-1",
    )
    assert service.get_garden(garden["id"])["name"] == "School courtyard"
    assert service.list_plants(garden["id"])[0]["name"] == "Sunflower"
    assert service.list_observations(garden["id"])[0]["id"] == observation["id"]
    assert len(service.list_audit_events()) == 3

def test_observation_must_reference_a_plant_in_the_same_garden():
    service = setup_service()
    first = service.create_garden("First")
    second = service.create_garden("Second")
    plant = service.add_plant(first["id"], "Basil")
    with pytest.raises(DomainValidationError):
        service.record_observation(second["id"], plant["id"], notes="Saw new leaves")

def test_unknown_garden_and_plant_raise_not_found():
    service = setup_service()
    with pytest.raises(EntityNotFoundError):
        service.list_plants("missing")
    garden = service.create_garden("Garden")
    with pytest.raises(EntityNotFoundError):
        service.record_observation(garden["id"], "missing", notes="Observation")

def test_archived_garden_is_readable_but_rejects_new_plants():
    service = setup_service()
    garden = service.create_garden("Garden")
    archived = service.archive_garden(garden["id"])
    assert archived["status"] == "archived"
    assert service.list_gardens() == []
    assert service.list_gardens(include_archived=True)[0]["id"] == garden["id"]
    with pytest.raises(DomainValidationError):
        service.add_plant(garden["id"], "Rose")

def test_care_task_completion_is_audited_and_guarded():
    service = setup_service()
    garden = service.create_garden("Garden")
    plant = service.add_plant(garden["id"], "Tomato")
    task = service.create_care_task(garden["id"], plant["id"], "Feed tomato", "2026-02-01", "fertilizing")
    completed = service.complete_care_task(task["id"], actor="gardener-1")
    assert completed["status"] == "completed"
    assert completed["completed_at"] is not None
    with pytest.raises(DomainValidationError):
        service.complete_care_task(task["id"])
    assert any(event["action"] == "care_task.completed" for event in service.list_audit_events())

def test_task_cannot_be_assigned_to_a_plant_from_another_garden():
    service = setup_service()
    first = service.create_garden("First")
    second = service.create_garden("Second")
    plant = service.add_plant(first["id"], "Lettuce")
    with pytest.raises(DomainValidationError):
        service.create_care_task(second["id"], plant["id"], "Water", "2026-02-01", "watering")
