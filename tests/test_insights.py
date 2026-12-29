from datetime import date

import pytest

from bloom_backyard_learning_and_outdoor_observation_manager import (
    DomainValidationError,
    GardenService,
    garden_observation_insights,
)


def test_observation_insights_detect_staleness_health_changes_and_height_decline():
    service = GardenService()
    garden = service.create_garden("Learning garden")
    tomato = service.add_plant(garden["id"], "Tomato")
    bean = service.add_plant(garden["id"], "Bean")
    service.record_observation(
        garden["id"], tomato["id"], observed_at="2026-04-01T08:00:00+00:00",
        height_cm=12, health_status="good",
    )
    service.record_observation(
        garden["id"], tomato["id"], observed_at="2026-04-05T08:00:00+00:00",
        height_cm=9, health_status="poor",
    )

    result = garden_observation_insights(
        service, garden["id"], as_of_date=date(2026, 4, 6), stale_after_days=7
    )

    assert result["plant_count"] == 2
    assert result["stale_plant_count"] == 1
    assert result["health_attention_count"] == 1
    assert result["height_decline_count"] == 1
    assert result["health_transition_count"] == 1
    tomato_report = next(item for item in result["plants"] if item["plant_id"] == tomato["id"])
    assert tomato_report["health_status"] == "poor"
    assert tomato_report["previous_health_status"] == "good"
    assert tomato_report["height_change_since_previous_measurement_cm"] == -3.0
    assert tomato_report["height_declined"] is True
    bean_report = next(item for item in result["plants"] if item["plant_id"] == bean["id"])
    assert bean_report["observation_stale"] is True


@pytest.mark.parametrize("days", [0, -1, 366, True, 1.5])
def test_observation_insights_reject_invalid_staleness_threshold(days):
    service = GardenService()
    garden = service.create_garden("Validation garden")
    with pytest.raises(DomainValidationError):
        garden_observation_insights(service, garden["id"], stale_after_days=days)


def test_observation_insights_reject_non_date_reference():
    service = GardenService()
    garden = service.create_garden("Validation garden")
    with pytest.raises(DomainValidationError):
        garden_observation_insights(service, garden["id"], as_of_date="2026-04-01")
