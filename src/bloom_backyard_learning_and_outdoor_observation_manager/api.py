"""Framework-neutral API facade.

Web frameworks can adapt these functions to HTTP routes without moving
business rules out of the service layer.
"""
from .analytics import garden_summary
from .care_planner import plan_watering
from .exports import export_garden_json
from .insights import garden_observation_insights
from .reporting import garden_health_report, export_observations_csv, export_care_tasks_csv
from .service import ProjectService
from .services.gardens import GardenService

# Preserve the original generic-record API while exposing the garden domain.
service = ProjectService()
garden_service = GardenService()


def create_record(payload: dict) -> dict:
    return service.create(payload)


def get_record(record_id: str) -> dict:
    return service.get(record_id)


def create_garden(name: str, location: str = "", notes: str = "", actor: str = "system") -> dict:
    return garden_service.create_garden(name, location, notes, actor)


def add_plant(garden_id: str, name: str, **attributes: object) -> dict:
    return garden_service.add_plant(garden_id, name, **attributes)


def record_observation(garden_id: str, plant_id: str, **measurements: object) -> dict:
    return garden_service.record_observation(garden_id, plant_id, **measurements)


def get_garden_analytics(garden_id: str) -> dict:
    return garden_summary(garden_service, garden_id)


def generate_watering_plan(garden_id: str, **options: object) -> list[dict]:
    return plan_watering(garden_service, garden_id, **options)


def export_garden(garden_id: str) -> str:
    return export_garden_json(garden_service, garden_id)


def get_garden_health_report(garden_id: str, **options: object) -> dict:
    return garden_health_report(garden_service, garden_id, **options)


def export_observations(garden_id: str) -> str:
    return export_observations_csv(garden_service, garden_id)


def export_care_tasks(garden_id: str) -> str:
    return export_care_tasks_csv(garden_service, garden_id)



def get_garden_observation_insights(garden_id: str, **options: object) -> dict:
    """Return observation freshness and recorded health/height changes."""
    return garden_observation_insights(garden_service, garden_id, **options)
