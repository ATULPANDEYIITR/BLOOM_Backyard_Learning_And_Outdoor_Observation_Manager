import pytest
from bloom_backyard_learning_and_outdoor_observation_manager.domain import DomainValidationError, Garden, Observation, Plant

def test_garden_normalizes_text_and_defaults_to_active():
    garden = Garden(name="  Learning Garden  ", location="  Courtyard ")
    assert garden.name == "Learning Garden"
    assert garden.location == "Courtyard"
    assert garden.status == "active"

@pytest.mark.parametrize("name", ["", "   ", None, 12])
def test_garden_rejects_invalid_name(name):
    with pytest.raises(DomainValidationError):
        Garden(name=name)

def test_plant_rejects_invalid_watering_interval():
    with pytest.raises(DomainValidationError):
        Plant(garden_id="g-1", name="Mint", watering_interval_days=0)

def test_plant_rejects_boolean_interval():
    with pytest.raises(DomainValidationError):
        Plant(garden_id="g-1", name="Mint", watering_interval_days=True)

def test_observation_requires_timezone_aware_datetime():
    with pytest.raises(DomainValidationError):
        Observation(garden_id="g-1", plant_id="p-1", observed_at="2026-01-01T10:00:00")

def test_observation_rejects_negative_height_and_leaf_count():
    with pytest.raises(DomainValidationError):
        Observation(garden_id="g-1", plant_id="p-1", height_cm=-0.1)
    with pytest.raises(DomainValidationError):
        Observation(garden_id="g-1", plant_id="p-1", leaf_count=-1)
