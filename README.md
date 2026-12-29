# BLOOM: Backyard Learning and Outdoor Observation Manager

BLOOM helps households, schools and community learning groups manage small gardens, record plant development, schedule routine care and turn outdoor observations into structured learning records.

## Current capabilities

- Create, list and archive gardens.
- Register plants with species, planting date and an optional watering interval.
- Record timezone-aware observations with plant height, leaf count, health status and notes.
- Enforce garden-to-plant relationships and reject writes to archived gardens.
- Create, complete and skip plant-care tasks.
- Generate non-duplicated watering tasks from plant-specific intervals.
- Calculate observed height change and average daily growth rate.
- Summarize latest plant health and identify overdue/upcoming care tasks.
- Detect stale observation records, recorded health-status transitions and changes between consecutive height measurements, with garden-level attention counts.
- Export observation history and care schedules as CSV.
- Produce garden summaries and versioned JSON exports.
- Persist gardens, plants, observations, tasks and audit events in a versioned SQLite database.
- Maintain an append-only audit event trail in the selected repository (in-memory or SQLite).
- Explore a colourful browser-based garden dashboard with plant search, health filters, observation entry, a growth journal, recent-observation feed, care checklist, JSON backup and CSV observation export.

## Interactive web experience

The static frontend lives in `web/`. Open `web/index.html` directly, or run:

```powershell
python -m http.server 8080
```

Then visit `http://localhost:8080/web/`.

The browser demo uses local storage and illustrative sample records. It is not connected to the Python service or SQLite database and does not provide multi-user synchronization. See [the web app guide](docs/web-app.md) for details.

## Python requirements

- Python 3.11 or newer.
- No runtime third-party dependencies.
- pytest for development and tests.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

## Quick start

```python
from datetime import date
from bloom_backyard_learning_and_outdoor_observation_manager import GardenService, SQLiteGardenRepository
from bloom_backyard_learning_and_outdoor_observation_manager.analytics import garden_summary
from bloom_backyard_learning_and_outdoor_observation_manager.care_planner import plan_watering
from bloom_backyard_learning_and_outdoor_observation_manager.exports import export_garden_json

repository = SQLiteGardenRepository("data/bloom.sqlite3")
service = GardenService(repository)
garden = service.create_garden("School courtyard", location="North block", actor="educator")
plant = service.add_plant(
    garden["id"], "Sunflower", species="Helianthus annuus",
    planted_on="2026-04-01", watering_interval_days=3,
)
service.record_observation(
    garden["id"], plant["id"], observed_at="2026-04-05T08:30:00+05:30",
    height_cm=14.2, leaf_count=5, health_status="good", actor="educator",
)
created_tasks = plan_watering(service, garden["id"], reference_date=date(2026, 4, 5))
summary = garden_summary(service, garden["id"])
json_backup = export_garden_json(service, garden["id"])
repository.close()
```

`GardenService` accepts a repository implementation. Use `InMemoryGardenRepository` for disposable state or `SQLiteGardenRepository("data/bloom.sqlite3")` for durable local storage with schema versioning, foreign keys and indexes. Close the SQLite repository during application shutdown and protect the database, WAL and shared-memory files using operating-system permissions. SQLite is a single-node persistence option, not a substitute for a managed multi-user database. The API facade in `api.py` is framework-neutral and can be adapted to FastAPI, Flask or another HTTP framework.

## Project layout

```text
src/bloom_backyard_learning_and_outdoor_observation_manager/
  domain.py          # Validated garden, plant, observation, task and audit entities
  repository.py      # Repository protocol and in-memory adapter
  sqlite_repository.py # Durable SQLite adapter and schema initialization
  services/          # Application workflows and lifecycle rules
  analytics.py       # Growth metrics and garden summaries
  care_planner.py    # Rule-based watering scheduler
  exports.py         # Versioned JSON snapshots
  reporting.py       # Plant health, care backlog and CSV reports
  insights.py        # Observation freshness and recorded plant trend insights
  api.py             # Framework-neutral API facade
  models.py          # Backward-compatible generic record model
  service.py         # Backward-compatible generic record service
web/                 # Responsive browser garden dashboard
app/                 # Compatibility wrappers for the original catalogue modules
tests/               # Unit and integration-oriented tests
docs/                # Architecture, API, security, operations and assessment notes
.github/workflows/   # Continuous integration
```

## Quality checks

```powershell
python -m pytest -q
python -m compileall -q src app tests
python -m pip check
```

GitHub Actions runs the test suite across supported Python versions, builds the package and audits installed dependencies.

## Architecture and limitations

See [architecture](docs/architecture.md), [API reference](docs/api.md), [security notes](docs/security.md), [operations guide](docs/operations.md), [web app guide](docs/web-app.md) and the [repository assessment and roadmap](docs/repository-assessment.md).

The default adapter remains in-memory; the optional SQLite adapter adds durable single-node persistence, but it is not a validated multi-user production deployment. The browser frontend is a separate local prototype and is not connected to the Python API or SQLite database. There is no PostgreSQL adapter, authentication provider, authorization policy, production web server, object-storage integration or deployment stack yet. The audit trail and exports are application-level functions, not a complete backup or tamper-proof compliance system. Do not use the current branch as a public multi-user production deployment until the P2 work in the roadmap is implemented and reviewed.

## License

MIT. See [LICENSE](LICENSE).
