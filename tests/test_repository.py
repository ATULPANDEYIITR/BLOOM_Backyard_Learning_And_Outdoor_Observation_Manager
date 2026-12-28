from bloom_backyard_learning_and_outdoor_observation_manager import GardenService, InMemoryGardenRepository

def test_repository_returns_defensive_snapshots():
    repository = InMemoryGardenRepository()
    service = GardenService(repository)
    garden = service.create_garden("Snapshot")
    first = repository.get_garden(garden["id"])
    assert first is not None
    second = repository.get_garden(garden["id"])
    assert second is not first
    assert second.name == first.name
