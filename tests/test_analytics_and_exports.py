import json
from bloom_backyard_learning_and_outdoor_observation_manager import GardenService
from bloom_backyard_learning_and_outdoor_observation_manager.analytics import garden_summary, plant_growth_metrics
from bloom_backyard_learning_and_outdoor_observation_manager.exports import EXPORT_SCHEMA_VERSION, export_garden_json

def test_growth_metrics_calculate_change_and_rate():
    observations = [
        {"observed_at": "2026-01-01T00:00:00+00:00", "height_cm": 5},
        {"observed_at": "2026-01-11T00:00:00+00:00", "height_cm": 15},
    ]
    report = plant_growth_metrics(observations)
    assert report["growth_cm"] == 10.0
    assert report["growth_rate_cm_per_day"] == 1.0
    assert report["measurement_count"] == 2

def test_growth_metrics_handle_missing_and_same_time_measurements():
    assert plant_growth_metrics([])["latest_height_cm"] is None
    one = [{"observed_at": "2026-01-01T00:00:00+00:00", "height_cm": 5}]
    assert plant_growth_metrics(one)["growth_rate_cm_per_day"] is None

def test_garden_summary_and_versioned_json_export():
    service = GardenService()
    garden = service.create_garden("Learning plot")
    plant = service.add_plant(garden["id"], "Beans", planted_on="2026-01-01")
    service.record_observation(garden["id"], plant["id"], observed_at="2026-01-01T00:00:00+00:00", height_cm=3)
    service.record_observation(garden["id"], plant["id"], observed_at="2026-01-05T00:00:00+00:00", height_cm=7)
    summary = garden_summary(service, garden["id"])
    assert summary["plant_count"] == 1
    assert summary["observation_count"] == 2
    assert summary["plants"][0]["growth"]["growth_cm"] == 4.0
    exported = json.loads(export_garden_json(service, garden["id"]))
    assert exported["schema_version"] == EXPORT_SCHEMA_VERSION
    assert exported["garden"]["id"] == garden["id"]
    assert len(exported["observations"]) == 2
