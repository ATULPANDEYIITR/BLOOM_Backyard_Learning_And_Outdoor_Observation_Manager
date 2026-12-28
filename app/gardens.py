"""Compatibility entry points for the canonical garden service."""
from bloom_backyard_learning_and_outdoor_observation_manager import GardenService, InMemoryGardenRepository

def create_service(repository=None) -> GardenService:
    """Create a service using an injected repository or an isolated in-memory one."""
    return GardenService(repository or InMemoryGardenRepository())

def health_check() -> dict[str, str]:
    return {"module": "gardens", "status": "ok"}
