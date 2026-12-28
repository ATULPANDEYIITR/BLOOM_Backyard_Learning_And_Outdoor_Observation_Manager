"""Compatibility helpers for plant registration."""
def register_plant(service, garden_id: str, name: str, **attributes) -> dict:
    return service.add_plant(garden_id, name, **attributes)

def health_check() -> dict[str, str]:
    return {"module": "plants", "status": "ok"}
