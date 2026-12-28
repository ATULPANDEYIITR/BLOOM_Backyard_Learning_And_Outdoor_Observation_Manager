import csv
from datetime import date
from io import StringIO
import pytest
from bloom_backyard_learning_and_outdoor_observation_manager import DomainValidationError, GardenService
from bloom_backyard_learning_and_outdoor_observation_manager.reporting import (
    export_care_tasks_csv, export_observations_csv, garden_health_report,
)


def test_garden_health_report_uses_latest_observation_and_due_dates():
    service = GardenService()
    garden = service.create_garden("Report garden")
    tomato = service.add_plant(garden["id"], "Tomato", species="Solanum", planted_on="2026-04-01")
    mint = service.add_plant(garden["id"], "Mint", planted_on="2026-04-01")
    service.record_observation(garden["id"], tomato["id"], observed_at="2026-04-02T08:00:00+00:00", health_status="fair", height_cm=4)
    service.record_observation(garden["id"], tomato["id"], observed_at="2026-04-08T08:00:00+00:00", health_status="good", height_cm=8)
    service.create_care_task(garden["id"], tomato["id"], "Late feed", "2026-04-09", "fertilizing")
    service.create_care_task(garden["id"], mint["id"], "Water mint", "2026-04-12", "watering")
    report = garden_health_report(service, garden["id"], as_of_date=date(2026, 4, 10))
    assert report["health_counts"] == {"excellent": 0, "good": 1, "fair": 0, "poor": 0, "unknown": 1}
    assert report["plants_without_observations"] == 1
    assert report["overdue_task_count"] == 1
    assert report["due_soon_task_count"] == 1
    assert report["plants"][0]["growth"]["latest_height_cm"] == 8.0


def test_health_report_validates_window_and_date():
    service = GardenService()
    garden = service.create_garden("Garden")
    with pytest.raises(DomainValidationError):
        garden_health_report(service, garden["id"], due_soon_days=91)
    with pytest.raises(DomainValidationError):
        garden_health_report(service, garden["id"], as_of_date="2026-04-10")


def test_csv_exports_preserve_commas_quotes_and_headers():
    service = GardenService()
    garden = service.create_garden("Garden")
    plant = service.add_plant(garden["id"], "Lemon", species="Citrus limon")
    service.record_observation(garden["id"], plant["id"], observed_at="2026-04-01T00:00:00+00:00", notes='Leaves are "bright", green')
    service.create_care_task(garden["id"], plant["id"], "Check leaves", "2026-04-02", notes="Look, then record")
    rows = list(csv.reader(StringIO(export_observations_csv(service, garden["id"]))))
    assert rows[0][2] == "plant_name"
    assert rows[1][2] == "Lemon"
    assert rows[1][-1] == 'Leaves are "bright", green'
    task_rows = list(csv.reader(StringIO(export_care_tasks_csv(service, garden["id"]))))
    assert task_rows[1][3] == "Check leaves"
    assert task_rows[1][-1] == "Look, then record"
