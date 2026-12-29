"""Durable SQLite adapter for the BLOOM garden repository contract."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from threading import RLock
from typing import Any

from .domain import AuditEvent, CareTask, Garden, Observation, Plant

SCHEMA_VERSION = 2


class SQLiteGardenRepository:
    """SQLite-backed repository with foreign keys, indexes and schema versioning.

    A single connection is protected by an in-process re-entrant lock. Use one
    repository instance per application process; SQLite coordinates file locks
    between processes. The file must be protected using operating-system access
    controls and included in a tested backup strategy.
    """

    def __init__(self, database_path: str | Path, *, timeout: float = 5.0) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        raw_path = str(database_path)
        if raw_path == ":memory:":
            self.database_path = raw_path
        else:
            path = Path(raw_path).expanduser()
            path.parent.mkdir(parents=True, exist_ok=True)
            self.database_path = str(path)
        self._connection = sqlite3.connect(
            self.database_path, timeout=timeout, check_same_thread=False
        )
        self._connection.row_factory = sqlite3.Row
        self._lock = RLock()
        self._connection.execute("PRAGMA foreign_keys = ON")
        if self.database_path != ":memory:":
            self._connection.execute("PRAGMA journal_mode = WAL")
        self._migrate()

    def _migrate(self) -> None:
        """Create the initial schema and reject databases from newer versions."""
        with self._lock, self._connection:
            version = int(self._connection.execute("PRAGMA user_version").fetchone()[0])
            if version > SCHEMA_VERSION:
                raise RuntimeError(
                    f"Database schema version {version} is newer than supported {SCHEMA_VERSION}"
                )
            if version == 0:
                statements = (
                    """CREATE TABLE gardens (
                        id TEXT PRIMARY KEY, name TEXT NOT NULL, location TEXT NOT NULL,
                        notes TEXT NOT NULL, status TEXT NOT NULL,
                        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                        CHECK (status IN ('active', 'archived'))
                    )""",
                    """CREATE TABLE plants (
                        id TEXT PRIMARY KEY, garden_id TEXT NOT NULL,
                        name TEXT NOT NULL, species TEXT NOT NULL, planted_on TEXT NOT NULL,
                        watering_interval_days INTEGER, notes TEXT NOT NULL, created_at TEXT NOT NULL,
                        UNIQUE (id, garden_id),
                        FOREIGN KEY (garden_id) REFERENCES gardens(id) ON DELETE RESTRICT,
                        CHECK (watering_interval_days IS NULL OR watering_interval_days BETWEEN 1 AND 365)
                    )""",
                    """CREATE TABLE observations (
                        id TEXT PRIMARY KEY, garden_id TEXT NOT NULL, plant_id TEXT NOT NULL,
                        observed_at TEXT NOT NULL, height_cm REAL, leaf_count INTEGER,
                        health_status TEXT NOT NULL, notes TEXT NOT NULL, created_at TEXT NOT NULL,
                        FOREIGN KEY (plant_id, garden_id) REFERENCES plants(id, garden_id) ON DELETE RESTRICT,
                        CHECK (height_cm IS NULL OR height_cm >= 0),
                        CHECK (leaf_count IS NULL OR leaf_count >= 0),
                        CHECK (health_status IN ('excellent', 'good', 'fair', 'poor', 'unknown'))
                    )""",
                    """CREATE TABLE care_tasks (
                        id TEXT PRIMARY KEY, garden_id TEXT NOT NULL, plant_id TEXT NOT NULL,
                        title TEXT NOT NULL, due_date TEXT NOT NULL, category TEXT NOT NULL,
                        status TEXT NOT NULL, notes TEXT NOT NULL, created_at TEXT NOT NULL,
                        completed_at TEXT,
                        FOREIGN KEY (plant_id, garden_id) REFERENCES plants(id, garden_id) ON DELETE RESTRICT,
                        CHECK (category IN ('watering', 'fertilizing', 'pruning', 'harvesting', 'other')),
                        CHECK (status IN ('pending', 'completed', 'skipped')),
                        CHECK (status != 'completed' OR completed_at IS NOT NULL)
                    )""",
                    """CREATE TABLE audit_events (
                        id TEXT PRIMARY KEY, action TEXT NOT NULL, resource_type TEXT NOT NULL,
                        resource_id TEXT NOT NULL, actor TEXT NOT NULL, metadata_json TEXT NOT NULL,
                        occurred_at TEXT NOT NULL
                    )""",
                    "CREATE INDEX idx_plants_garden_id ON plants(garden_id)",
                    "CREATE INDEX idx_observations_garden_time ON observations(garden_id, observed_at)",
                    "CREATE INDEX idx_observations_plant_time ON observations(plant_id, observed_at)",
                    "CREATE INDEX idx_care_tasks_garden_due ON care_tasks(garden_id, due_date)",
                    "CREATE INDEX idx_care_tasks_plant_due ON care_tasks(plant_id, due_date)",
                    "CREATE INDEX idx_audit_resource_time ON audit_events(resource_id, occurred_at)",
                )
                for statement in statements:
                    self._connection.execute(statement)
                self._connection.execute("PRAGMA user_version = 1")
                version = 1

            if version == 1:
                # Version 1 omitted the NOT NULL constraint on care-task timestamps.
                self._connection.execute(
                    """CREATE TABLE care_tasks_v2 (
                        id TEXT PRIMARY KEY, garden_id TEXT NOT NULL, plant_id TEXT NOT NULL,
                        title TEXT NOT NULL, due_date TEXT NOT NULL, category TEXT NOT NULL,
                        status TEXT NOT NULL, notes TEXT NOT NULL, created_at TEXT NOT NULL,
                        completed_at TEXT,
                        FOREIGN KEY (plant_id, garden_id) REFERENCES plants(id, garden_id) ON DELETE RESTRICT,
                        CHECK (category IN ('watering', 'fertilizing', 'pruning', 'harvesting', 'other')),
                        CHECK (status IN ('pending', 'completed', 'skipped')),
                        CHECK (status != 'completed' OR completed_at IS NOT NULL)
                    )"""
                )
                self._connection.execute(
                    """INSERT INTO care_tasks_v2
                       (id, garden_id, plant_id, title, due_date, category, status,
                        notes, created_at, completed_at)
                       SELECT id, garden_id, plant_id, title, due_date, category, status,
                              notes, created_at, completed_at FROM care_tasks"""
                )
                self._connection.execute("DROP TABLE care_tasks")
                self._connection.execute("ALTER TABLE care_tasks_v2 RENAME TO care_tasks")
                self._connection.execute(
                    "CREATE INDEX idx_care_tasks_garden_due ON care_tasks(garden_id, due_date)"
                )
                self._connection.execute(
                    "CREATE INDEX idx_care_tasks_plant_due ON care_tasks(plant_id, due_date)"
                )
                self._connection.execute("PRAGMA user_version = 2")

    def _upsert(self, table: str, item: Any, fields: tuple[str, ...]) -> None:
        values = asdict(item)
        columns = ("id",) + fields
        placeholders = ", ".join("?" for _ in columns)
        assignments = ", ".join(f"{column}=excluded.{column}" for column in fields)
        sql = (
            f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT(id) DO UPDATE SET {assignments}"
        )
        self._connection.execute(sql, tuple(values[column] for column in columns))

    def save_garden(self, item: Garden) -> None:
        fields = ("name", "location", "notes", "status", "created_at", "updated_at")
        with self._lock, self._connection:
            self._upsert("gardens", item, fields)

    def get_garden(self, item_id: str) -> Garden | None:
        with self._lock:
            row = self._connection.execute("SELECT * FROM gardens WHERE id = ?", (item_id,)).fetchone()
            return Garden(**dict(row)) if row is not None else None

    def list_gardens(self) -> list[Garden]:
        with self._lock:
            rows = self._connection.execute("SELECT * FROM gardens ORDER BY created_at, id").fetchall()
            return [Garden(**dict(row)) for row in rows]

    def save_plant(self, item: Plant) -> None:
        fields = ("garden_id", "name", "species", "planted_on", "watering_interval_days", "notes", "created_at")
        with self._lock, self._connection:
            self._upsert("plants", item, fields)

    def get_plant(self, item_id: str) -> Plant | None:
        with self._lock:
            row = self._connection.execute("SELECT * FROM plants WHERE id = ?", (item_id,)).fetchone()
            return Plant(**dict(row)) if row is not None else None

    def list_plants(self, garden_id: str) -> list[Plant]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT * FROM plants WHERE garden_id = ? ORDER BY planted_on, name, id", (garden_id,)
            ).fetchall()
            return [Plant(**dict(row)) for row in rows]

    def save_observation(self, item: Observation) -> None:
        fields = ("garden_id", "plant_id", "observed_at", "height_cm", "leaf_count", "health_status", "notes", "created_at")
        with self._lock, self._connection:
            self._upsert("observations", item, fields)

    def list_observations(self, garden_id: str, plant_id: str | None = None) -> list[Observation]:
        with self._lock:
            if plant_id is None:
                rows = self._connection.execute(
                    "SELECT * FROM observations WHERE garden_id = ? ORDER BY observed_at, id", (garden_id,)
                ).fetchall()
            else:
                rows = self._connection.execute(
                    "SELECT * FROM observations WHERE garden_id = ? AND plant_id = ? ORDER BY observed_at, id",
                    (garden_id, plant_id),
                ).fetchall()
            return [Observation(**dict(row)) for row in rows]

    def save_task(self, item: CareTask) -> None:
        fields = ("garden_id", "plant_id", "title", "due_date", "category", "status", "notes", "created_at", "completed_at")
        with self._lock, self._connection:
            self._upsert("care_tasks", item, fields)

    def get_task(self, item_id: str) -> CareTask | None:
        with self._lock:
            row = self._connection.execute("SELECT * FROM care_tasks WHERE id = ?", (item_id,)).fetchone()
            return CareTask(**dict(row)) if row is not None else None

    def list_tasks(self, garden_id: str, plant_id: str | None = None) -> list[CareTask]:
        with self._lock:
            if plant_id is None:
                rows = self._connection.execute(
                    "SELECT * FROM care_tasks WHERE garden_id = ? ORDER BY due_date, created_at, id", (garden_id,)
                ).fetchall()
            else:
                rows = self._connection.execute(
                    "SELECT * FROM care_tasks WHERE garden_id = ? AND plant_id = ? ORDER BY due_date, created_at, id",
                    (garden_id, plant_id),
                ).fetchall()
            return [CareTask(**dict(row)) for row in rows]

    def append_audit_event(self, item: AuditEvent) -> None:
        with self._lock, self._connection:
            self._connection.execute(
                """INSERT INTO audit_events
                   (id, action, resource_type, resource_id, actor, metadata_json, occurred_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (item.id, item.action, item.resource_type, item.resource_id, item.actor,
                 json.dumps(item.metadata, sort_keys=True), item.occurred_at),
            )

    def list_audit_events(self, resource_id: str | None = None) -> list[AuditEvent]:
        with self._lock:
            if resource_id is None:
                rows = self._connection.execute(
                    "SELECT * FROM audit_events ORDER BY occurred_at, id"
                ).fetchall()
            else:
                rows = self._connection.execute(
                    "SELECT * FROM audit_events WHERE resource_id = ? ORDER BY occurred_at, id",
                    (resource_id,),
                ).fetchall()
            events = []
            for row in rows:
                data = dict(row)
                data["metadata"] = json.loads(data.pop("metadata_json"))
                events.append(AuditEvent(**data))
            return events

    def close(self) -> None:
        """Close the underlying connection. The instance must not be reused."""
        with self._lock:
            self._connection.close()

    def __enter__(self) -> "SQLiteGardenRepository":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()
