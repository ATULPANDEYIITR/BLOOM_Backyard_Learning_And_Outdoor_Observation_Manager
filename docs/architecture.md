# Architecture

## Application boundaries

BLOOM uses a small layered Python architecture and keeps runtime dependencies at zero.

1. **Domain (`domain.py`)**: immutable dataclasses represent gardens, plants, observations, care tasks and audit events. Constructors normalize text and validate dates, timezones, numeric measurements, enumerated states and field lengths.
2. **Repository (`repository.py`)**: `GardenRepository` defines persistence operations. `InMemoryGardenRepository` is the reference adapter; it synchronizes access with an `RLock` and returns defensive copies.
3. **Application services (`services/gardens.py`)**: `GardenService` applies lifecycle, ownership and cross-entity rules before calling the repository. Mutation events are appended to the repository audit stream.
4. **Use-case services**: `care_planner.py` produces idempotent date-specific watering tasks; `analytics.py` computes growth from recorded measurements; `exports.py` creates a versioned snapshot.
5. **API facade (`api.py`)**: exposes framework-neutral Python functions. HTTP routing, authentication and serialization policy belong in a future web adapter.

## Main data relationships

- A garden contains plants.
- A plant belongs to exactly one garden.
- An observation references both a garden and a plant; the service verifies that the plant belongs to that garden.
- A care task references a garden and plant, has a due date and uses a constrained lifecycle (`pending`, `completed`, `skipped`).
- Audit events identify the action, resource, actor label and event time.

## Data and time conventions

- Calendar fields use ISO-8601 `YYYY-MM-DD` dates.
- Event timestamps must include a timezone and are normalized to UTC.
- Plant measurements are centimetres and leaf counts are non-negative integers.
- Growth rate is computed only when at least two height observations have distinct timestamps. It is a descriptive metric, not a horticultural prediction.
- The watering planner uses the latest completed watering task, or `planted_on` if there is no completed task. It does not infer soil moisture, rainfall or species-specific horticultural truth.

## Compatibility

The original `ProjectService` remains available. The legacy `app/` modules delegate to the canonical package for garden, plant, observation, analytics, seasonal-care and archive use cases.

## Persistence evolution

A future SQLite adapter should be the first durable implementation, with explicit migrations, foreign keys and indexes on `garden_id`, `plant_id`, `observed_at` and `due_date`. A PostgreSQL adapter can follow when multi-user concurrency and hosted deployment requirements are established. Services depend on the repository protocol so storage changes do not require domain rewrites.

## Current limits

The default repository is process-local memory. There is no transaction manager spanning records and audit events, no multi-process locking, no user identity provider, no role enforcement, no HTTP server, no frontend and no deployment configuration. The repository interface is an extension seam, not evidence that those capabilities already exist.
