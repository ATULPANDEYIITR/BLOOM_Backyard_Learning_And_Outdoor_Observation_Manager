# SQLite persistence

BLOOM includes a durable SQLite repository adapter that implements the same `GardenRepository` protocol as the in-memory adapter. It uses Python's standard-library `sqlite3` module and adds no runtime package dependency.

## Use

```python
from bloom_backyard_learning_and_outdoor_observation_manager import (
    GardenService,
    SQLiteGardenRepository,
)

repository = SQLiteGardenRepository("data/bloom.sqlite3")
service = GardenService(repository)
garden = service.create_garden("Community plot")
plant = service.add_plant(garden["id"], "Basil", watering_interval_days=3)

# At application shutdown:
repository.close()
```

The adapter creates the parent directory when needed. Passing `:memory:` selects a transient SQLite database; use a file path to retain records across process restarts. A repository instance owns one connection protected by an in-process lock. Use one repository instance per application process; SQLite manages its file locks across processes.

## Schema and integrity

- `PRAGMA user_version` records schema version 2.
- Foreign keys require each plant to reference an existing garden.
- Composite plant/garden foreign keys prevent observations and care tasks from linking a plant to a different garden.
- Database CHECK constraints cover garden status, watering intervals, measurements, health values, care categories and task status.
- Indexes support garden plant lists, chronological observations, care-task due-date lists and audit lookup.
- File-backed databases use WAL journaling; foreign-key enforcement is enabled on each connection.
- SQL values are passed as bound parameters. Table and column identifiers in the internal upsert helper come only from application constants.

- Care-task creation timestamps are required at the database layer.

## Migration policy

The adapter creates schema version 2 for an empty database and refuses to open a database whose `user_version` is newer than the code supports. Version 2 rebuilds the care-task table to enforce `created_at NOT NULL`, preserving task rows and recreating indexes. When adding a schema change, increment `SCHEMA_VERSION` and implement an explicit sequential migration for every previously supported version. Do not edit a deployed schema in place or reset `user_version` to bypass a migration.

## Operations and security

The adapter is appropriate for local and single-node persistence. It does not provide encryption at rest, online backup orchestration, multi-region replication, connection pooling, or a distributed transaction manager. Restrict access to the database and its `-wal` and `-shm` companion files, encrypt the underlying storage when required, and test restore procedures.

Each service operation and its audit append are currently separate repository transactions. A process failure between those writes can leave a committed record without its corresponding audit event. Do not describe the audit store as tamper-proof or compliance-grade.

Use a managed PostgreSQL service and a dedicated adapter when deploying multiple application instances or requiring managed backups and concurrent workloads.
