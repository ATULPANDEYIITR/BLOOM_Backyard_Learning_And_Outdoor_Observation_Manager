import sqlite3
import pytest
from bloom_backyard_learning_and_outdoor_observation_manager import (
    GardenService, Observation, Plant, SQLiteGardenRepository,
)


def test_sqlite_repository_persists_domain_records_and_audit(tmp_path):
    database = tmp_path / "data" / "bloom.sqlite3"
    repository = SQLiteGardenRepository(database)
    service = GardenService(repository)
    garden = service.create_garden("Durable garden", actor="educator")
    plant = service.add_plant(garden["id"], "Tomato", planted_on="2026-03-01", watering_interval_days=2)
    observation = service.record_observation(
        garden["id"], plant["id"], observed_at="2026-03-03T10:00:00+00:00",
        height_cm=8.5, leaf_count=3, health_status="good", actor="educator",
    )
    task = service.create_care_task(garden["id"], plant["id"], "Water tomato", "2026-03-04", "watering")
    repository.close()

    reopened = SQLiteGardenRepository(database)
    restored = GardenService(reopened)
    assert restored.get_garden(garden["id"])["name"] == "Durable garden"
    assert restored.list_plants(garden["id"])[0]["id"] == plant["id"]
    assert restored.list_observations(garden["id"])[0]["id"] == observation["id"]
    assert restored.list_care_tasks(garden["id"])[0]["id"] == task["id"]
    assert len(restored.list_audit_events()) == 4
    assert restored.list_audit_events()[0]["actor"] == "educator"
    reopened.close()


def test_sqlite_enforces_garden_plant_relationships(tmp_path):
    repository = SQLiteGardenRepository(tmp_path / "bloom.sqlite3")
    service = GardenService(repository)
    first = service.create_garden("First")
    second = service.create_garden("Second")
    plant = service.add_plant(first["id"], "Basil")
    foreign_observation = Observation(
        garden_id=second["id"], plant_id=plant["id"],
        observed_at="2026-02-01T00:00:00+00:00", notes="Cross-garden mismatch",
    )
    with pytest.raises(sqlite3.IntegrityError):
        repository.save_observation(foreign_observation)
    repository.close()


def test_sqlite_rejects_future_schema_versions(tmp_path):
    database = tmp_path / "future.sqlite3"
    connection = sqlite3.connect(database)
    connection.execute("PRAGMA user_version = 99")
    connection.close()
    with pytest.raises(RuntimeError, match="newer than supported"):
        SQLiteGardenRepository(database)


def test_sqlite_enforces_positive_watering_interval_constraint(tmp_path):
    repository = SQLiteGardenRepository(tmp_path / "constraints.sqlite3")
    with pytest.raises(sqlite3.IntegrityError):
        repository.save_plant(Plant(garden_id="missing", name="Mint", watering_interval_days=2))
    repository.close()



def test_sqlite_schema_v2_enforces_care_task_created_at(tmp_path):
    repository = SQLiteGardenRepository(tmp_path / "schema-v2.sqlite3")
    version = repository._connection.execute("PRAGMA user_version").fetchone()[0]
    columns = {
        row["name"]: row for row in repository._connection.execute("PRAGMA table_info(care_tasks)")
    }
    assert version == 2
    assert columns["created_at"]["notnull"] == 1
    repository.close()


def test_sqlite_migrates_version_one_care_task_table(tmp_path):
    database = tmp_path / "legacy-v1.sqlite3"
    repository = SQLiteGardenRepository(database)
    service = GardenService(repository)
    garden = service.create_garden("Migration garden")
    plant = service.add_plant(garden["id"], "Pea")
    task = service.create_care_task(garden["id"], plant["id"], "Water", "2026-05-01")
    repository._connection.execute("PRAGMA user_version = 1")
    repository.close()

    migrated = SQLiteGardenRepository(database)
    assert migrated._connection.execute("PRAGMA user_version").fetchone()[0] == 2
    assert migrated.get_task(task["id"]).title == "Water"
    columns = {
        row["name"]: row for row in migrated._connection.execute("PRAGMA table_info(care_tasks)")
    }
    assert columns["created_at"]["notnull"] == 1
    migrated.close()
