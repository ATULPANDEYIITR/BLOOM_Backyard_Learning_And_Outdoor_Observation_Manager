# Framework-neutral API reference

The package facade lives in `src/bloom_backyard_learning_and_outdoor_observation_manager/api.py`. It can be adapted to HTTP routes, but this repository does not currently ship an HTTP server.

## GardenService methods

| Method | Purpose |
|---|---|
| `create_garden(name, location="", notes="", actor="system")` | Create a garden and audit the event. |
| `get_garden(garden_id)` | Retrieve one garden. |
| `list_gardens(include_archived=False)` | List active gardens by default. |
| `archive_garden(garden_id, actor="system")` | Archive a garden; repeated archive calls are safe. |
| `add_plant(garden_id, name, ...)` | Register a plant and optional watering interval. |
| `list_plants(garden_id)` | List a garden's plants. |
| `record_observation(garden_id, plant_id, ...)` | Add a timestamped measurement or note. |
| `list_observations(garden_id, plant_id=None)` | List observations in time order. |
| `create_care_task(...)` | Schedule a plant-care activity. |
| `list_care_tasks(garden_id, plant_id=None)` | List tasks by due date. |
| `complete_care_task(task_id, actor="system")` | Complete a pending task once. |
| `skip_care_task(task_id, actor="system")` | Skip a pending task once. |
| `list_audit_events(resource_id=None)` | Read recorded domain events. |

## Supporting functions

- `plan_watering(service, garden_id, reference_date=None, horizon_days=7)` creates missing watering tasks; horizon is limited to 1–90 days.
- `plant_growth_metrics(observations)` returns earliest/latest measured heights, net change and rate per day.
- `garden_summary(service, garden_id)` returns plant, observation and task counts plus per-plant metrics.
- `garden_health_report(service, garden_id, as_of_date=None, due_soon_days=7)` reports latest plant health, observation freshness, overdue tasks and tasks due soon.
- `garden_observation_insights(service, garden_id, as_of_date=None, stale_after_days=14)` reports stale observations, health-status transitions and height changes between consecutive measurements. The framework-neutral facade exposes this as `get_garden_observation_insights(garden_id, **options)`.
- `export_observations_csv(service, garden_id)` and `export_care_tasks_csv(service, garden_id)` create quoted CSV exports.
- `garden_export_dict(service, garden_id)` and `export_garden_json(service, garden_id)` create a schema-versioned snapshot.

## Errors

- `DomainValidationError`: invalid input, unsupported state or cross-garden relationship.
- `EntityNotFoundError`: referenced garden, plant or task does not exist.
- `KeyError`: retained generic `ProjectService.get` lookup failure.

An HTTP adapter should map validation errors to 400/422, missing resources to 404, and unexpected failures to 500 without returning stack traces to clients. Add authentication and per-garden authorization before exposing the facade to a network.

## Reporting details

The health report uses each plant's latest recorded observation; plants without observations are counted as `unknown`. Overdue and due-soon counts include only pending care tasks. The reference date is injectable for repeatable scheduled jobs and tests. CSV exports contain recorded data only and do not infer or fabricate measurements.


## Observation insight semantics

Observation insights use the latest recorded observation per plant and compare it with the immediately preceding observation for health-status transitions. Height change compares the two most recent observations that contain a height measurement. A plant is marked stale when it has no observations or its latest observation is older than the configurable threshold. Negative height changes and `fair`/`poor` health states are surfaced as attention signals, not diagnoses or care prescriptions. No unrecorded values are inferred.
