import pytest
from bloom_backyard_learning_and_outdoor_observation_manager import DomainValidationError, GardenService
from bloom_backyard_learning_and_outdoor_observation_manager.service import ProjectService

def test_generic_service_defends_against_reserved_field_spoofing_and_aliasing():
    service = ProjectService()
    payload = {"name": "Existing client", "id": "forged"}
    record = service.create(payload)
    payload["name"] = "mutated"
    assert record["id"] != "forged"
    assert service.get(record["id"])["name"] == "Existing client"
    assert "created_at" in record

def test_generic_service_rejects_empty_payload_and_unknown_ids():
    service = ProjectService()
    with pytest.raises(ValueError):
        service.create({})
    with pytest.raises(KeyError):
        service.get("missing")

def test_legacy_app_modules_delegate_to_canonical_domain():
    from app.gardens import create_service
    from app.plants import register_plant
    from app.observations import record_plant_observation
    service = create_service()
    garden = service.create_garden("Compatibility")
    plant = register_plant(service, garden["id"], "Pea")
    observation = record_plant_observation(service, garden["id"], plant["id"], notes="Two new shoots")
    assert observation["notes"] == "Two new shoots"

def test_service_rejects_empty_observation():
    service = GardenService()
    garden = service.create_garden("Garden")
    plant = service.add_plant(garden["id"], "Pea")
    with pytest.raises(DomainValidationError):
        service.record_observation(garden["id"], plant["id"])
