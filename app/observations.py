"""Compatibility helpers for plant observations."""
def record_plant_observation(service, garden_id: str, plant_id: str, **measurements) -> dict:
    return service.record_observation(garden_id, plant_id, **measurements)

def health_check() -> dict[str, str]:
    return {"module": "observations", "status": "ok"}
