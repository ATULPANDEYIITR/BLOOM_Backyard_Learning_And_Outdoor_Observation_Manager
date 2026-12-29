# Initial repository assessment and development roadmap

Assessment date: 2026-12-28. Source: live GitHub default branch before this development branch was created.

## Baseline facts

- Default branch: `main`; public repository; push permission available to the connected account.
- Initial state: one commit, one branch, no pull requests, and a small Python-only scaffold.
- Approximately 25 paths were present, including the basic package, extension modules, tests and CI workflow.
- Packaging targets Python 3.10+ and has no runtime dependencies; pytest is the only declared development dependency.
- The installable `src/` package contained a generic in-memory record service. The root `app/` modules were generic placeholders and were not connected to the package's use cases.
- There was no frontend, web framework, database schema, migration system, authentication, authorization, media storage or deployment configuration.
- The only Actions run failed during `pip install -e ".[dev]"`; the runner log identified a TOML parse error at line 1, column 1. The original `pyproject.toml` begins with a UTF-8 BOM. Pytest was skipped.
- The README had malformed/corrupted references and described persistence, authentication, auditing and deployment as work still required.

## Material weaknesses

1. No real garden/plant/observation domain model or relationship enforcement.
2. Application state was owned by a generic service dictionary and disappeared on process exit.
3. The root modules contained generic payload-copy placeholders.
4. A record payload could override reserved `id` metadata in the original response merge order.
5. No garden-specific task lifecycle, care scheduler or growth calculations existed.
6. Tests exercised only basic generic record creation and validation.
7. CI tested one Python version, with no package build, compile check or dependency audit.
8. No repository assessment, API guide, security model or operational guide existed.

## Prioritized roadmap (24 opportunities)

| ID | Area | Development opportunity | Priority |
|---|---|---|---|
| 1 | Architecture | Formalize garden, plant, observation and care-task domain entities | P0 |
| 2 | Architecture | Introduce an injectable repository contract | P0 |
| 3 | Backend | Enforce field, date, timezone and numeric validation | P0 |
| 4 | Backend | Implement garden create/list/archive workflows | P0 |
| 5 | Backend | Implement plant registration and garden association | P0 |
| 6 | Backend | Implement timestamped plant observations | P0 |
| 7 | Database | Extend SQLite persistence with forward migrations and operational restore validation | P1 |
| 8 | Database | Add PostgreSQL adapter for multi-user deployments | P2 |
| 9 | API | Add a versioned HTTP API and request/response schemas | P2 |
| 10 | Security | Add authentication, session management and passwordless/SSO integration | P2 |
| 11 | Security | Enforce family, educator and administrator permissions | P2 |
| 12 | Audit | Persist immutable audit records with retention controls | P1/P2 |
| 13 | Analytics | Calculate growth rates and garden outcome summaries | P1 |
| 14 | Automation | Generate deduplicated plant-care schedules | P1 |
| 15 | Automation | Add weather-aware recommendations with a verified weather provider | P2 |
| 16 | Media | Add image storage, metadata, upload limits and malware scanning | P2 |
| 17 | Learning | Add classroom activities, observation journals and learning objectives | P2 |
| 18 | Reporting | Add seasonal reports and CSV/PDF exports | P2 |
| 19 | Frontend | Build responsive garden, plant and observation interfaces | P2 |
| 20 | Frontend | Add charts, accessible forms and offline-friendly capture | P2 |
| 21 | Quality | Expand domain, service, API and security test coverage | P0/P1 |
| 22 | DevOps | Add a multi-version CI matrix, package build and dependency audit | P1 |
| 23 | Deployment | Add containerization, HTTPS, backups and restore runbooks after selecting the runtime | P2 |
| 24 | Monitoring | Add structured logging, metrics, health/readiness and alerting | P2 |

## Work completed in this development branch

- Introduced validated immutable domain entities, a repository protocol, a defensive in-memory adapter and a durable SQLite adapter with versioned schema, constraints and indexes.
- Added garden/plant/observation/task lifecycle services and mutation audit events.
- Preserved the generic record API and tightened reserved-field handling and defensive copies.
- Connected the original `app/` modules to the canonical package through compatibility wrappers.
- Added growth analytics, a rule-based watering planner, versioned JSON export, plant-health/care-backlog reporting, CSV exports and a framework-neutral API facade.
- Expanded tests for validation, lifecycle, relationships, task state, scheduler idempotency, analytics, CSV/JSON exports, compatibility and SQLite persistence/constraints.

## Remaining work

PostgreSQL, atomic audit transactions, authentication/authorization, public HTTP endpoints, frontend, media, real weather integration and production deployment require architectural choices and separate implementation/validation milestones.


## Follow-up hardening (2026-12-29)

- CI evidence showed Python 3.10 cannot install `filelock>=4.3.0`; available fixed versions require Python 3.11+. The package minimum and CI matrix are aligned at Python 3.11 rather than weakening the dependency floor or skipping the audit.
- SQLite schema version 2 repairs the care-task `created_at` declaration, preserves existing rows and indexes, and enforces NOT NULL.


## Observation insights milestone (2026-12-29)

- Added deterministic, date-injectable observation freshness and trend reporting.
- Exposes per-plant stale status, health-state transitions, consecutive height-measurement changes and aggregate attention counts.
- Added validation and regression tests for missing observations, negative height changes, health transitions and invalid thresholds.
- Explicitly documents that insight signals are descriptive and do not diagnose plant disease or infer unrecorded horticultural conditions.
